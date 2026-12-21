"""Tilemap editor application and controller."""

from __future__ import annotations

import argparse
import json
import math
import pathlib
from collections.abc import Sequence

import pygame

from .. import GUI as _GUI
from .. import layer as _layer
from .. import profile as _profile
from ..base import Border, Padding, ToolBarItemProperty, Vec2
from ..binary_map import BinaryMapContents, read_binary_map, write_binary_map
from ..Scene.tilemap import MapData, MapLayer, Tilemap
from .canvas import MapCanvas
from .tiles import TilePreview, decode_tile_image, encode_tile_image, load_tiles

_WINDOW_SIZE = (1280, 800)
_SIDEBAR_WIDTH = 300
_CANVAS_ORIGIN = (310, 60)
_PALETTE_COLUMNS = 5


class TilemapEditor:
    def __init__(
        self,
        tileset_path: str | pathlib.Path | None = None,
        map_path: str | pathlib.Path | None = "map.pgmap",
        width: int = 20,
        height: int = 15,
        tile_size: int = 32,
        sprite_padding: int = 0,
        offset_x: int = 0,
        offset_y: int = 0,
    ) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Map width and height must be positive.")
        if tile_size <= 0:
            raise ValueError("Tile size must be positive.")
        if sprite_padding < 0 or offset_x < 0 or offset_y < 0:
            raise ValueError("Sprite padding and offsets must be non-negative.")

        self.map_path = pathlib.Path(map_path) if map_path is not None else None
        self.tile_size = tile_size
        self.sprite_padding = sprite_padding
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.sprites: list[pygame.Surface] = []
        if (
            self.map_path is not None
            and self.map_path.exists()
            and self._is_binary_path(self.map_path)
        ):
            contents = read_binary_map(self.map_path)
            self.tile_size = contents.tile_size
            self.sprites = [
                decode_tile_image(sprite, self.tile_size) for sprite in contents.sprites
            ]
            self.map_data = self._map_data_from_binary(contents)
            if tileset_path is not None:
                self.sprites.extend(
                    load_tiles(
                        tileset_path,
                        self.tile_size,
                        sprite_padding,
                        offset_x,
                        offset_y,
                    )
                )
        else:
            if tileset_path is not None:
                self.sprites = load_tiles(
                    tileset_path, tile_size, sprite_padding, offset_x, offset_y
                )
            self.map_data = self._load_or_create_map(width, height)
        self.current_layer_index = 0
        self.selected_tile = 0
        self.scroll_x: float = 0.0
        self.scroll_y: float = 0.0
        self.zoom = 1.0
        self.fill_mode = False

        self.gui_layer: _layer.Layer | None = None
        self.canvas: MapCanvas | None = None
        self.status_label: _GUI.Label | None = None
        self.layer_label: _GUI.Label | None = None
        self.tile_label: _GUI.Label | None = None
        self.palette_grid: _GUI.GridContainer | None = None
        self.palette_empty_label: _GUI.Label | None = None
        self.toolbar: _GUI.ToolBar | None = None
        self.tile_previews: list[TilePreview] = []
        self.is_dirty = False
        self.status = (
            f"Editing {self.map_path}" if self.map_path is not None else "New level"
        )

    @staticmethod
    def _is_binary_path(path: pathlib.Path) -> bool:
        return path.suffix.lower() == ".pgmap"

    @staticmethod
    def _map_data_from_binary(contents: BinaryMapContents) -> MapData:
        layers = [MapLayer(layer.name, layer.data) for layer in contents.layers]
        if not layers:
            layers.append(
                MapLayer(
                    "ground",
                    [
                        [-1 for _ in range(contents.width)]
                        for _ in range(contents.height)
                    ],
                )
            )
        return MapData(contents.width, contents.height, layers)

    def _load_or_create_map(self, width: int, height: int) -> MapData:
        if self.map_path is not None and self.map_path.exists():
            tilemap = Tilemap()
            tilemap.load(self.map_path)
            if tilemap.map_data is None:
                raise RuntimeError(f"Tilemap was not loaded from {self.map_path}.")
            if not tilemap.map_data.map_datas:
                tilemap.map_data.map_datas.append(
                    MapLayer(
                        "ground",
                        [
                            [-1 for _ in range(tilemap.map_data.width)]
                            for _ in range(tilemap.map_data.height)
                        ],
                    )
                )
            return tilemap.map_data

        return MapData(
            width,
            height,
            [
                MapLayer("ground", [[-1 for _ in range(width)] for _ in range(height)]),
                MapLayer(
                    "collision",
                    [[-1 for _ in range(width)] for _ in range(height)],
                ),
            ],
        )

    @property
    def current_layer(self) -> MapLayer:
        return self.map_data.map_datas[self.current_layer_index]

    def _set_status(self, message: str) -> None:
        self.status = message
        if self.status_label is not None:
            self.status_label.set_text(message)

    def _write_map(self, path: pathlib.Path) -> bool:
        try:
            if self._is_binary_path(path):
                write_binary_map(
                    path,
                    self.map_data.width,
                    self.map_data.height,
                    self.tile_size,
                    [(layer.name, layer.data) for layer in self.map_data.map_datas],
                    [encode_tile_image(sprite) for sprite in self.sprites],
                )
            else:
                payload = {
                    "width": self.map_data.width,
                    "height": self.map_data.height,
                    "layers": [
                        {"name": layer.name, "data": layer.data}
                        for layer in self.map_data.map_datas
                    ],
                }
                with path.open("w", encoding="utf-8", newline="\n") as file:
                    json.dump(payload, file, ensure_ascii=False, indent=2)
                    file.write("\n")
        except (OSError, ValueError, pygame.error) as error:
            self._set_status(f"Save failed: {error}")
            return False
        self.map_path = path
        self.is_dirty = False
        self._set_status(f"Saved {path}")
        return True

    def save(self) -> bool:
        if self.map_path is None:
            return self.save_as()
        return self._write_map(self.map_path)

    def save_as(self) -> bool:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        try:
            initial_file = (
                self.map_path.name if self.map_path is not None else "map.pgmap"
            )
            selected_path = filedialog.asksaveasfilename(
                parent=root,
                title="Save Tilemap",
                initialfile=initial_file,
                defaultextension=".pgmap",
                filetypes=[
                    ("Py-GDK binary maps", "*.pgmap"),
                    ("JSON maps", "*.json"),
                ],
            )
        finally:
            root.destroy()
        if not selected_path:
            return False
        return self._write_map(pathlib.Path(selected_path))

    def _confirm_discard_changes(self) -> bool:
        if not self.is_dirty:
            return True

        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        try:
            answer = messagebox.askyesnocancel(
                "Unsaved changes",
                "Save changes before continuing?",
                parent=root,
            )
        finally:
            root.destroy()
        if answer is None:
            return False
        if answer:
            return self.save()
        return True

    def open_map_dialog(self) -> None:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        try:
            selected_path = filedialog.askopenfilename(
                parent=root,
                title="Open Tilemap",
                filetypes=[
                    ("Tilemap files", "*.pgmap *.json"),
                    ("Py-GDK binary maps", "*.pgmap"),
                    ("JSON maps", "*.json"),
                ],
            )
        finally:
            root.destroy()
        if not selected_path or not self._confirm_discard_changes():
            return
        try:
            self.load_map(pathlib.Path(selected_path))
        except (OSError, ValueError) as error:
            self._set_status(f"Open failed: {error}")

    def load_sprite_sheets_dialog(self) -> None:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        try:
            selected_paths = filedialog.askopenfilenames(
                parent=root,
                title="Load Sprite Sheets",
                filetypes=[
                    ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif"),
                    ("All files", "*.*"),
                ],
            )
        finally:
            root.destroy()
        if not selected_paths:
            return

        try:
            self.add_sprite_sheets(selected_paths)
        except (OSError, pygame.error, ValueError) as error:
            self._set_status(f"Sprite load failed: {error}")

    def add_sprite_sheets(self, paths: Sequence[str | pathlib.Path]) -> int:
        if not paths:
            return 0

        loaded_sprites: list[pygame.Surface] = []
        for path in paths:
            loaded_sprites.extend(
                load_tiles(
                    path,
                    self.tile_size,
                    self.sprite_padding,
                    self.offset_x,
                    self.offset_y,
                )
            )

        self.sprites.extend(loaded_sprites)
        if self.selected_tile >= len(self.sprites):
            self.selected_tile = 0
        self._refresh_tile_palette()
        if self.canvas is not None:
            self.canvas.set_dirty()
        self._set_status(
            f"Loaded {len(loaded_sprites)} sprites from {len(paths)} sheet(s)"
        )
        return len(loaded_sprites)

    def load_map(self, path: pathlib.Path) -> None:
        contents: BinaryMapContents | None = None
        sprites: list[pygame.Surface] | None = None
        if self._is_binary_path(path):
            contents = read_binary_map(path)
            map_data = self._map_data_from_binary(contents)
            sprites = [
                decode_tile_image(sprite, contents.tile_size)
                for sprite in contents.sprites
            ]
        else:
            tilemap = Tilemap()
            tilemap.load(path)
            if tilemap.map_data is None:
                raise RuntimeError(f"Tilemap was not loaded from {path}.")
            map_data = tilemap.map_data
            if not map_data.map_datas:
                map_data.map_datas.append(
                    MapLayer(
                        "ground",
                        [
                            [-1 for _ in range(map_data.width)]
                            for _ in range(map_data.height)
                        ],
                    )
                )
        self.map_data = map_data
        if contents is not None and sprites is not None:
            self.sprites = sprites
            self.tile_size = contents.tile_size
            self.selected_tile = 0
        self.map_path = path
        self.current_layer_index = 0
        self.scroll_x = 0
        self.scroll_y = 0
        self.zoom = 1.0
        self.is_dirty = False
        self._update_layer_label()
        self._refresh_tile_palette()
        if self.canvas is not None:
            self.canvas.set_dirty()
        self._set_status(f"Opened {path}")

    def new_level(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Map width and height must be positive.")
        self.map_data = MapData(
            width,
            height,
            [
                MapLayer(
                    name,
                    [[-1 for _ in range(width)] for _ in range(height)],
                )
                for name in ("ground", "collision")
            ],
        )
        self.map_path = None
        self.current_layer_index = 0
        self.scroll_x = 0
        self.scroll_y = 0
        self.zoom = 1.0
        self.is_dirty = True
        self._update_layer_label()
        if self.canvas is not None:
            self.canvas.set_dirty()
        self._set_status(f"Created new {width}x{height} level")

    def new_level_dialog(self) -> None:
        if not self._confirm_discard_changes():
            return

        import tkinter as tk
        from tkinter import simpledialog

        root = tk.Tk()
        root.withdraw()
        try:
            width = simpledialog.askinteger(
                "New Level",
                "Width in tiles:",
                initialvalue=self.map_data.width,
                minvalue=1,
                parent=root,
            )
            if width is None:
                return
            height = simpledialog.askinteger(
                "New Level",
                "Height in tiles:",
                initialvalue=self.map_data.height,
                minvalue=1,
                parent=root,
            )
        finally:
            root.destroy()
        if height is not None:
            self.new_level(width, height)

    def exit_editor(self) -> None:
        if self._confirm_discard_changes():
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    def select_layer(self, index: int) -> None:
        if not 0 <= index < len(self.map_data.map_datas):
            raise IndexError(f"Tilemap layer index out of range: {index}")
        self.current_layer_index = index
        self._update_layer_label()
        if self.canvas is not None:
            self.canvas.set_dirty()

    def _update_layer_label(self) -> None:
        if self.layer_label is not None:
            self.layer_label.set_text(f"Layer: {self.current_layer.name}")

    def cycle_layer(self, direction: int) -> None:
        self.select_layer(
            (self.current_layer_index + direction) % len(self.map_data.map_datas)
        )

    def add_layer(self) -> None:
        index = 1
        while any(layer.name == f"layer_{index}" for layer in self.map_data.map_datas):
            index += 1
        self.map_data.map_datas.append(
            MapLayer(
                f"layer_{index}",
                [
                    [-1 for _ in range(self.map_data.width)]
                    for _ in range(self.map_data.height)
                ],
            )
        )
        self.select_layer(len(self.map_data.map_datas) - 1)
        self.is_dirty = True
        self._set_status(f"Added {self.current_layer.name}")

    def select_collision_layer(self) -> None:
        for index, layer in enumerate(self.map_data.map_datas):
            if layer.name == "collision":
                self.select_layer(index)
                return

        self.map_data.map_datas.append(
            MapLayer(
                "collision",
                [
                    [-1 for _ in range(self.map_data.width)]
                    for _ in range(self.map_data.height)
                ],
            )
        )
        self.select_layer(len(self.map_data.map_datas) - 1)
        self.is_dirty = True
        self._set_status("Added collision layer")

    def select_tile(self, index: int) -> None:
        if not 0 <= index < len(self.sprites):
            raise IndexError(f"Tileset index out of range: {index}")
        self.selected_tile = index
        for preview in self.tile_previews:
            preview.selected = preview.tile_index == index
            preview.set_dirty()
        if self.palette_grid is not None:
            self.palette_grid.set_dirty()
        if self.tile_label is not None:
            self.tile_label.set_text(f"Tile: {index}")

    def _refresh_tile_palette(self) -> None:
        preview_size = min(44, max(24, self.tile_size))
        self.tile_previews = [
            TilePreview(self, index, sprite, preview_size)
            for index, sprite in enumerate(self.sprites)
        ]
        if self.palette_grid is not None:
            self.palette_grid.grid_col = max(
                1,
                math.ceil(len(self.tile_previews) / _PALETTE_COLUMNS),
            )
            self.palette_grid.set_items(self.tile_previews)
        if self.palette_empty_label is not None:
            self.palette_empty_label.visible = not self.sprites
        if self.tile_label is not None:
            self.tile_label.set_text(
                f"Tile: {self.selected_tile}" if self.sprites else "Tile: none"
            )

    def paint_at(self, x: int, y: int, button: int) -> None:
        if not (0 <= x < self.map_data.width and 0 <= y < self.map_data.height):
            return
        if self.current_layer.name == "collision":
            value = 1 if button == 1 else -1
        else:
            if not self.sprites:
                self._set_status("Load sprites before painting.")
                return
            value = self.selected_tile if button == 1 else -1
        if self.current_layer.data[y][x] == value:
            return
        self.current_layer.data[y][x] = value
        self.is_dirty = True
        if self.canvas is not None:
            self.canvas.set_dirty()

    def fill_at(self, x: int, y: int, button: int) -> int:
        if not (0 <= x < self.map_data.width and 0 <= y < self.map_data.height):
            return 0
        if self.current_layer.name == "collision":
            value = 1 if button == 1 else -1
        else:
            if not self.sprites:
                self._set_status("Load sprites before painting.")
                return 0
            value = self.selected_tile if button == 1 else -1

        layer_data = self.current_layer.data
        original = layer_data[y][x]
        if original == value:
            return 0

        pending = [(x, y)]
        changed = 0
        while pending:
            current_x, current_y = pending.pop()
            if (
                not 0 <= current_x < self.map_data.width
                or not 0 <= current_y < self.map_data.height
                or layer_data[current_y][current_x] != original
            ):
                continue
            layer_data[current_y][current_x] = value
            changed += 1
            pending.extend(
                (
                    (current_x - 1, current_y),
                    (current_x + 1, current_y),
                    (current_x, current_y - 1),
                    (current_x, current_y + 1),
                )
            )

        if changed:
            self.is_dirty = True
            if self.canvas is not None:
                self.canvas.set_dirty()
            self._set_status(f"Filled {changed} cells")
        return changed

    def set_fill_mode(self, enabled: bool) -> None:
        self.fill_mode = enabled
        self._set_status(
            "Flood fill tool selected" if enabled else "Paint tool selected"
        )

    def zoom_in(self) -> None:
        if self.canvas is not None:
            self.canvas.zoom_at(1.25)

    def zoom_out(self) -> None:
        if self.canvas is not None:
            self.canvas.zoom_at(0.8)

    def reset_zoom(self) -> None:
        if self.canvas is not None:
            self.canvas.set_zoom(1.0)

    def _position(self, element: _GUI.base.Element, x: int, y: int) -> None:
        element.pos = Vec2(x, y)

    def _make_label(self, text: str, x: int, y: int) -> _GUI.Label:
        label = _GUI.Label(
            0,
            0,
            text,
            _profile.default_textAttributes,
            padding=Padding(2),
        )
        self._position(label, x, y)
        return label

    def _make_button(
        self,
        text: str,
        x: int,
        y: int,
        width: int,
        callback,
    ) -> _GUI.Button:
        button = _GUI.Button(
            0,
            0,
            width,
            32,
            text=text,
            color=(55, 66, 82),
            border=Border(1, (110, 125, 145)),
            padding=Padding(3),
            callback_clicked=callback,
        )
        self._position(button, x, y)
        return button

    def build_gui(self) -> _layer.Layer:
        gui_layer = _layer.Layer()
        canvas_width = _WINDOW_SIZE[0] - _CANVAS_ORIGIN[0] - 20
        canvas_height = _WINDOW_SIZE[1] - _CANVAS_ORIGIN[1] - 20
        self.canvas = MapCanvas(self, canvas_width, canvas_height)
        self._position(self.canvas, *_CANVAS_ORIGIN)

        toolbar = _GUI.ToolBar(
            _profile.default_textAttributes,
            toolbar_background=_GUI.Background((42, 47, 56)),
            dropdownMenu_background=_GUI.Background((48, 54, 64)),
            padding=Padding(4),
            border=Border(0, (110, 125, 145)),
        )
        toolbar.push_item(
            ToolBarItemProperty(
                "File",
                [
                    ("New Level", self.new_level_dialog),
                    ("Open...", self.open_map_dialog),
                    ("Load Sprites...", self.load_sprite_sheets_dialog),
                    ("Save", self.save),
                    ("Save As...", self.save_as),
                    ("Exit", self.exit_editor),
                ],
            )
        )
        toolbar.push_item(
            ToolBarItemProperty(
                "Tools",
                [
                    ("Paint", lambda: self.set_fill_mode(False)),
                    ("Flood Fill", lambda: self.set_fill_mode(True)),
                ],
            )
        )
        toolbar.push_item(
            ToolBarItemProperty(
                "View",
                [
                    ("Zoom In", self.zoom_in),
                    ("Zoom Out", self.zoom_out),
                    ("Reset Zoom", self.reset_zoom),
                ],
            )
        )
        self.toolbar = toolbar

        sidebar = _GUI.Box(
            0,
            0,
            _SIDEBAR_WIDTH,
            _WINDOW_SIZE[1],
            color=(35, 39, 46),
            padding=Padding(0),
        )
        self._position(sidebar, 0, 0)
        gui_layer.attach(sidebar, self.canvas)

        title = self._make_label("Py-GDK Tilemap Editor", 12, 34)
        gui_layer.attach(title)

        buttons = [
            self._make_button("Add layer", 10, 64, 132, self.add_layer),
            self._make_button(
                "Collision",
                152,
                64,
                138,
                self.select_collision_layer,
            ),
            self._make_button("Prev layer", 10, 104, 132, lambda: self.cycle_layer(-1)),
            self._make_button("Next layer", 152, 104, 138, lambda: self.cycle_layer(1)),
        ]
        gui_layer.attach(*buttons)

        self.layer_label = self._make_label(
            f"Layer: {self.current_layer.name}", 10, 146
        )
        self.tile_label = self._make_label(f"Tile: {self.selected_tile}", 10, 174)
        palette_title = self._make_label("Tileset (click to select)", 10, 202)
        gui_layer.attach(self.layer_label, self.tile_label, palette_title)

        self._refresh_tile_palette()
        grid = _GUI.GridContainer(
            0,
            0,
            _SIDEBAR_WIDTH - 16,
            _WINDOW_SIZE[1] - 258,
            max(1, math.ceil(len(self.tile_previews) / _PALETTE_COLUMNS)),
            _PALETTE_COLUMNS,
            background=_GUI.Background((25, 28, 33)),
            padding=Padding(4),
            items=self.tile_previews,
            bar_style=_GUI.ScrollBarStyle(width=6),
            lock_horizontal_scroll=True,
            space=4,
        )
        self._position(grid, 8, 228)
        self.palette_grid = grid
        self.palette_empty_label = self._make_label(
            "No sprites loaded",
            16,
            244,
        )
        self.palette_empty_label.visible = not self.sprites
        gui_layer.attach(grid, self.palette_empty_label)

        self.status_label = self._make_label(
            self.status,
            320,
            _CANVAS_ORIGIN[1] - 26,
        )
        controls = self._make_label(
            "Paint/Fill: left click   Erase: right click   Ctrl+Wheel: zoom   WASD: move",
            320,
            _WINDOW_SIZE[1] - 28,
        )
        gui_layer.attach(self.status_label, controls)
        gui_layer.attach(toolbar)
        self.gui_layer = gui_layer
        if self.sprites:
            self.select_tile(self.selected_tile)
        elif self.tile_label is not None:
            self.tile_label.set_text("Tile: none")
        return gui_layer


def open_editor(
    tileset_path: str | pathlib.Path | None = None,
    map_path: str | pathlib.Path | None = "map.pgmap",
    *,
    width: int = 20,
    height: int = 15,
    tile_size: int = 32,
    sprite_padding: int = 0,
    offset_x: int = 0,
    offset_y: int = 0,
) -> None:
    from .. import init as _init
    from .. import run as _run

    if _profile.window is not None or (
        pygame.display.get_init() and pygame.display.get_surface() is not None
    ):
        raise RuntimeError(
            "The tilemap editor must run outside an active pygame display/game loop."
        )
    if width <= 0 or height <= 0:
        raise ValueError("Map width and height must be positive.")
    if tile_size <= 0:
        raise ValueError("Tile size must be positive.")
    if sprite_padding < 0 or offset_x < 0 or offset_y < 0:
        raise ValueError("Sprite padding and offsets must be non-negative.")

    _profile.resizable = True
    _profile.surface_fill_screen = True
    _init(
        title="Py-GDK Tilemap Editor",
        fps=60,
        width=_WINDOW_SIZE[0],
        height=_WINDOW_SIZE[1],
        mapSprite_size=tile_size,
        window_width=_WINDOW_SIZE[0],
        window_height=_WINDOW_SIZE[1],
    )

    previous_layer = _layer.LayerManager.current_layer
    layer_name = "_pygdk_tilemap_editor"
    suffix = 1
    while layer_name in _layer.LayerManager.layer_stack:
        layer_name = f"_pygdk_tilemap_editor_{suffix}"
        suffix += 1

    try:
        editor = TilemapEditor(
            tileset_path,
            map_path,
            width,
            height,
            tile_size,
            sprite_padding,
            offset_x,
            offset_y,
        )
        gui_layer = editor.build_gui()
        _layer.LayerManager.pushLayer(layer_name, gui_layer)
        _layer.LayerManager.current_layer = gui_layer
        _run()
    finally:
        _layer.LayerManager.layer_stack.pop(layer_name, None)
        _layer.LayerManager.current_layer = previous_layer
        pygame.quit()
        _profile.window = None
        _profile.clock = None
        _profile._gdk_executed = False


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Edit Py-GDK tilemaps and embedded sprite bundles."
    )
    parser.add_argument("--tileset", help="Initial tile sheet image (optional).")
    parser.add_argument(
        "--map",
        default="map.pgmap",
        help="Map path; .pgmap bundles and .json maps are supported.",
    )
    parser.add_argument("--width", type=int, default=20, help="New map width in tiles.")
    parser.add_argument(
        "--height", type=int, default=15, help="New map height in tiles."
    )
    parser.add_argument(
        "--tile-size", type=int, default=32, help="Tile width/height in pixels."
    )
    parser.add_argument(
        "--padding", type=int, default=0, help="Pixels between tiles in the sheet."
    )
    parser.add_argument(
        "--offset-x", type=int, default=0, help="Tileset horizontal image offset."
    )
    parser.add_argument(
        "--offset-y", type=int, default=0, help="Tileset vertical image offset."
    )
    args = parser.parse_args()
    open_editor(
        args.tileset,
        args.map,
        width=args.width,
        height=args.height,
        tile_size=args.tile_size,
        sprite_padding=args.padding,
        offset_x=args.offset_x,
        offset_y=args.offset_y,
    )


if __name__ == "__main__":
    main()


__all__ = ["TilemapEditor", "main", "open_editor"]
