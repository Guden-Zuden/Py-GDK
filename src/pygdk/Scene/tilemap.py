from __future__ import annotations

import io
import json
import pathlib
from dataclasses import dataclass as _dataclass
from typing import Any as _Any

import pygame as _pg

from .. import profile as _profile
from .. import sprite as _sprite
from ..base import *
from ..binary_map import read_binary_map


def _reject_duplicate_json_keys(pairs: list[tuple[str, _Any]]) -> dict[str, _Any]:
    result: dict[str, _Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key {key!r}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"non-standard JSON constant {value!r}")


def _parse_map_data(data: _Any, filepath: str | pathlib.Path) -> MapData:
    context = f"Invalid tilemap data in {filepath}"
    if not isinstance(data, dict):
        raise ValueError(f"{context}: root must be a JSON object.")

    width = data.get("width")
    height = data.get("height")
    if not isinstance(width, int) or isinstance(width, bool) or width <= 0:
        raise ValueError(f"{context}: 'width' must be a positive integer.")
    if not isinstance(height, int) or isinstance(height, bool) or height <= 0:
        raise ValueError(f"{context}: 'height' must be a positive integer.")

    layers = data.get("layers")
    if not isinstance(layers, list):
        raise ValueError(f"{context}: 'layers' must be an array.")

    parsed_layers: list[MapLayer] = []
    layer_names: set[str] = set()
    for layer_index, layer in enumerate(layers):
        layer_context = f"{context}: layer at index {layer_index}"
        if not isinstance(layer, dict):
            raise ValueError(f"{layer_context} must be a JSON object.")

        name = layer.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{layer_context} must have a non-empty string 'name'.")
        if name in layer_names:
            raise ValueError(f"{context}: duplicate layer name {name!r}.")
        layer_names.add(name)

        layer_data = layer.get("data")
        if not isinstance(layer_data, list):
            raise ValueError(f"{layer_context} ('{name}') must have array 'data'.")
        if len(layer_data) != height:
            raise ValueError(
                f"{layer_context} ('{name}') has {len(layer_data)} rows; "
                f"expected {height}."
            )

        rows: list[list[int]] = []
        for row_index, row in enumerate(layer_data):
            if not isinstance(row, list):
                raise ValueError(
                    f"{layer_context} ('{name}') row {row_index} must be an array."
                )
            if len(row) != width:
                raise ValueError(
                    f"{layer_context} ('{name}') row {row_index} has "
                    f"{len(row)} tiles; expected {width}."
                )

            parsed_row: list[int] = []
            for column_index, tile in enumerate(row):
                if not isinstance(tile, int) or isinstance(tile, bool) or tile < -1:
                    raise ValueError(
                        f"{layer_context} ('{name}') tile at "
                        f"({column_index}, {row_index}) must be a "
                        "non-negative integer or -1 for an empty cell."
                    )
                parsed_row.append(tile)
            rows.append(parsed_row)

        parsed_layers.append(MapLayer(name, rows))

    return MapData(width, height, parsed_layers)


class MapDataManager:
    def __init__(self, width: int, height: int, init_sprite_num: int):
        self.map_datas = {}
        self.sprites = []

        self.map_datas["width"] = width
        self.map_datas["height"] = height
        self.map_datas["layers"] = {
            "ground": [[init_sprite_num for x in range(width)] for j in range(height)]
        }

    def load_sprite(self):  # Not yet.
        from tkinter import filedialog

        file_object = filedialog.askopenfile(filetypes=[("JSONファイル", "*.json")])
        if file_object:
            sprite = _sprite.Sprite()
            # sprite.load_tile(file_object.name, sprite_size, sprite_padding, )
            # TODO


@_dataclass
class MapLayer:
    name: str
    data: list[list[int]]


@_dataclass
class MapData:
    width: int
    height: int
    map_datas: list[MapLayer]


@_dataclass
class _Viewport:
    start_x: int
    end_x: int
    start_y: int
    end_y: int

    def get_width(self):
        return self.end_x - self.start_x

    def get_height(self):
        return self.end_y - self.start_y


def _get_viewport(map_w: int, map_h: int, offset_x: float, offset_y: float):
    assert _profile.window is not None

    halfsize = _profile.sprite_size / 2

    # begin of map_x
    if offset_x > -halfsize:
        start_mx = 0
    elif offset_x > -(map_w * _profile.sprite_size - halfsize):
        start_mx = int(abs(offset_x + halfsize)) // _profile.sprite_size + 1
    else:
        start_mx = map_w - 1

    # right of maptile
    _offset_x = offset_x + (map_w - 1) * _profile.sprite_size

    # end of map_x
    if _offset_x < _profile.width + halfsize:
        end_mx = map_w - 1
    elif _offset_x < (_profile.width + (map_w - 1) * _profile.sprite_size - halfsize):
        end_mx = map_w - (
            int(abs(_offset_x + halfsize - _profile.width)) // _profile.sprite_size + 1
        )
    else:
        end_mx = 0

    # begin of map_y
    if offset_y > -halfsize:
        start_my = 0
    elif offset_y > -(map_h * _profile.sprite_size - halfsize):
        start_my = int(abs(offset_y + halfsize)) // _profile.sprite_size + 1
    else:
        start_my = map_h - 1

    # left of maptile
    _offset_y = offset_y + (map_h - 1) * _profile.sprite_size

    # end of map_y
    if _offset_y < _profile.height + halfsize:
        end_my = map_h - 1
    elif _offset_y < (_profile.height + (map_h - 1) * _profile.sprite_size - halfsize):
        end_my = map_h - (
            int(abs(_offset_y + halfsize - _profile.height)) // _profile.sprite_size + 1
        )
    else:
        end_my = 0

    return (start_mx, end_mx, start_my, end_my)


class Tilemap:
    def __init__(self, sprite: _sprite.Sprite | None = None) -> None:
        self.x, self.y = 0, 0

        if sprite:
            self.map_sprite = sprite
        else:
            self.map_sprite = _sprite.Sprite()

        self.map_data: MapData | None = None
        self.collision_data: list[list[int]] = []
        self.viewport = _Viewport(0, 0, 0, 0)

        self.__loaded = False
        self.__warned = False

    def load(self, filepath: str | pathlib.Path):
        """Load a JSON map or a self-contained .pgmap bundle."""
        if pathlib.Path(filepath).suffix.lower() == ".pgmap":
            contents = read_binary_map(filepath)
            map_data = MapData(
                contents.width,
                contents.height,
                [MapLayer(layer.name, layer.data) for layer in contents.layers],
            )
            sprites: list[_pg.Surface] = []
            target_size = _profile.sprite_size or contents.tile_size
            for index, image_data in enumerate(contents.sprites):
                try:
                    image = _pg.image.load(io.BytesIO(image_data), "tile.png")
                except _pg.error as error:
                    raise ValueError(
                        f"Invalid embedded tile image {index} in {filepath}: {error}"
                    ) from error
                if image.get_size() != (contents.tile_size, contents.tile_size):
                    raise ValueError(
                        f"Invalid embedded tile image {index} in {filepath}: "
                        f"expected {contents.tile_size}x{contents.tile_size} pixels."
                    )
                if _pg.display.get_init() and _pg.display.get_surface() is not None:
                    image = image.convert_alpha()
                else:
                    image = image.copy()
                if image.get_size() != (target_size, target_size):
                    image = _pg.transform.scale(image, (target_size, target_size))
                sprites.append(image)

            map_sprite = _sprite.Sprite()
            map_sprite.sprites = sprites
            collision_data = next(
                (
                    layer.data
                    for layer in map_data.map_datas
                    if layer.name == "collision"
                ),
                [],
            )
            self.map_sprite = map_sprite
            self.map_data = map_data
            self.collision_data = collision_data
            self.__loaded = True
            self.__warned = False
            return

        try:
            with open(filepath, "r", encoding="utf-8") as file:
                data = json.load(
                    file,
                    object_pairs_hook=_reject_duplicate_json_keys,
                    parse_constant=_reject_json_constant,
                )
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid tilemap JSON in {filepath}: {error}") from error
        except UnicodeDecodeError as error:
            raise ValueError(
                f"Tilemap JSON in {filepath} must be UTF-8 encoded."
            ) from error
        except ValueError as error:
            raise ValueError(f"Invalid tilemap JSON in {filepath}: {error}") from error

        map_data = _parse_map_data(data, filepath)
        collision_data = next(
            (layer.data for layer in map_data.map_datas if layer.name == "collision"),
            [],
        )
        self.map_data = map_data
        self.collision_data = collision_data
        self.__loaded = True

    def update_viewport(self, offset_x: float, offset_y: float):
        assert _profile.window
        assert self.map_data
        (
            self.viewport.start_x,
            self.viewport.end_x,
            self.viewport.start_y,
            self.viewport.end_y,
        ) = _get_viewport(self.map_data.width, self.map_data.height, offset_x, offset_y)

    def draw_collision(self, offset_x: float, offset_y: float):
        assert _profile.sprite_size
        assert self.map_data

        if self.__loaded == False:
            return
        self.update_viewport(offset_x, offset_y)

        for x in range(self.viewport.get_width()):
            for y in range(self.viewport.get_height()):
                _x = x + self.viewport.start_x
                _y = y + self.viewport.start_y

                rect_x = _x * _profile.sprite_size - offset_x
                rect_y = _y * _profile.sprite_size - offset_y

                for layer in self.map_data.map_datas:
                    if layer.name == "collision":
                        self.map_sprite.draw_border(layer.data[_y][_x], rect_x, rect_y)

    def update(self):
        pass

    def draw(self, offset_x: float, offset_y: float):
        assert _profile.sprite_size

        if self.__loaded == False:
            if self.__warned == False:
                print("warning: There are not map data.")
                self.__warned = True
            return

        assert self.map_data

        self.update_viewport(-offset_x, -offset_y)
        for x in range(self.viewport.get_width() + 1):
            for y in range(self.viewport.get_height() + 1):
                _x = x + self.viewport.start_x
                _y = y + self.viewport.start_y

                rect_x = _x * _profile.sprite_size - offset_x
                rect_y = _y * _profile.sprite_size - offset_y

                for layer in self.map_data.map_datas:
                    if layer.name != "collision":
                        tile_index = layer.data[_y][_x]
                        if tile_index >= 0 and self.map_sprite.sprites:
                            self.map_sprite.draw(tile_index, rect_x, rect_y)
