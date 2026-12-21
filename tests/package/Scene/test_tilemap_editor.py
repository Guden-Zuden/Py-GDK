import json
import math
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import pygdk as GDK
from pygdk import GUI, mouse, profile
from pygdk import time as gdk_time
from pygdk.base import Vec2
from pygdk.binary_map import read_binary_map
from pygdk.Editor.canvas import rasterize_line
from pygdk.Scene.tilemap import MapData, MapLayer, Tilemap
from pygdk.tilemap_editor import _TilemapEditor


class TestTilemapEditor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.screen = pygame.display.set_mode((480, 320))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def create_editor(self, directory: str) -> _TilemapEditor:
        tileset_path = Path(directory) / "tiles.png"
        tileset = pygame.Surface((32, 16), pygame.SRCALPHA)
        tileset.fill((20, 200, 80, 255))
        tileset.fill((40, 80, 220, 255), (16, 0, 16, 16))
        pygame.image.save(tileset, tileset_path)
        return _TilemapEditor(
            tileset_path,
            Path(directory) / "map.json",
            2,
            2,
            16,
            0,
            0,
            0,
        )

    def test_paint_erase_and_save_empty_sentinel(self):
        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)

            editor.paint_at(0, 0, 1)
            self.assertEqual(editor.current_layer.data[0][0], 0)
            editor.paint_at(0, 0, 3)
            self.assertEqual(editor.current_layer.data[0][0], -1)

            editor.select_collision_layer()
            editor.paint_at(0, 0, 1)
            self.assertEqual(editor.current_layer.data[0][0], 1)

            editor.add_layer()
            self.assertEqual(editor.current_layer.name, "layer_1")
            editor.save()

            loaded = Tilemap()
            loaded.load(Path(directory) / "map.json")

        assert loaded.map_data is not None
        self.assertEqual(loaded.map_data.map_datas[0].data[0][0], -1)
        self.assertEqual(loaded.collision_data[0][0], 1)

    def test_new_level_and_open_restore_level_state(self):
        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)
            editor.new_level(3, 2)

            self.assertTrue(editor.is_dirty)
            self.assertIsNone(editor.map_path)
            self.assertEqual((editor.map_data.width, editor.map_data.height), (3, 2))
            self.assertEqual(editor.current_layer.data, [[-1] * 3 for _ in range(2)])

            saved_path = Path(directory) / "new-level.json"
            self.assertTrue(editor._write_map(saved_path))
            editor.new_level(1, 1)
            editor.load_map(saved_path)

            self.assertFalse(editor.is_dirty)
            self.assertEqual((editor.map_data.width, editor.map_data.height), (3, 2))

    def test_ui_is_built_from_pygdk_gui_elements(self):
        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)
            gui_layer = editor.build_gui()
            with (
                patch.object(profile, "window", SimpleNamespace(surface=self.screen)),
                patch.object(mouse, "_pos", Vec2(0, 0)),
            ):
                gui_layer.update()
                gui_layer.draw()
                editor.select_tile(1)
                self.assertTrue(editor.palette_grid._dirty)
                gui_layer.update()
                gui_layer.draw()
                editor.new_level(60, 60)
                gui_layer.update()
                gui_layer.draw()

        self.assertIsInstance(editor.canvas, GUI.Box)
        self.assertIsInstance(editor.toolbar, GUI.ToolBar)
        self.assertTrue(
            any(isinstance(item, GUI.Button) for item in gui_layer._GUIComponent_stack)
        )
        self.assertTrue(
            any(
                isinstance(item, GUI.GridContainer)
                for item in gui_layer._GUIComponent_stack
            )
        )
        self.assertEqual(
            [item.name for item in editor.toolbar.toolbar_properties],
            ["File", "Tools", "View"],
        )
        self.assertEqual(
            [button._text for button in editor.toolbar._dropdown_buttons[0]],
            [
                "New Level",
                "Open...",
                "Load Sprites...",
                "Save",
                "Save As...",
                "Exit",
            ],
        )
        self.assertEqual(editor.status_label.pos.tuple, (320, 34))
        self.assertGreaterEqual(
            editor.status_label.pos.y,
            editor.toolbar.size.height,
        )
        self.assertEqual(
            tuple(editor.tile_previews[1].surface.get_at((1, 1)))[:3],
            (255, 220, 80),
        )

    def test_toolbar_dropdown_draws_in_front_of_editor_widgets(self):
        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)
            gui_layer = editor.build_gui()
            toolbar = editor.toolbar
            toolbar.on_clicked_toolbar_item(toolbar.toolbar_properties[0])

            with patch.object(
                profile,
                "window",
                SimpleNamespace(surface=self.screen),
            ):
                self.screen.fill((0, 0, 0))
                gui_layer.draw()
                menu = toolbar.VC_DropDownMenu
                position = (
                    int(menu.abs_pos.x + menu.size.width - 2),
                    int(menu.abs_pos.y + 44),
                )
                pixel = self.screen.get_at(position)

        self.assertIs(gui_layer._GUIComponent_stack[-1], toolbar)
        self.assertEqual(tuple(pixel)[:3], (48, 54, 64))

    def test_wasd_pans_smoothly_and_respects_map_bounds(self):
        class PressedKeys:
            def __init__(self, pressed: set[int]) -> None:
                self.pressed = pressed

            def __getitem__(self, key: int) -> bool:
                return key in self.pressed

        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)
            editor.new_level(80, 80)
            editor.build_gui()
            canvas = editor.canvas
            editor.scroll_x = 100
            editor.scroll_y = 100

            def pan_with(keys: set[int], delta_time: float) -> None:
                with (
                    patch.object(
                        pygame.key,
                        "get_pressed",
                        return_value=PressedKeys(keys),
                    ),
                    patch.object(gdk_time, "dt", delta_time),
                ):
                    canvas._pan_with_keyboard()

            pan_with({pygame.K_d}, 0.02)
            self.assertAlmostEqual(editor.scroll_x, 112)
            pan_with({pygame.K_s}, 0.01)
            self.assertAlmostEqual(editor.scroll_y, 106)
            pan_with({pygame.K_a}, 0.02)
            self.assertAlmostEqual(editor.scroll_x, 100)
            pan_with({pygame.K_w}, 0.01)
            self.assertAlmostEqual(editor.scroll_y, 100)

            editor.scroll_x = 0
            pan_with({pygame.K_a}, 0.02)
            self.assertEqual(editor.scroll_x, 0)
            max_scroll_x, _ = canvas._scroll_limits()
            editor.scroll_x = max_scroll_x - 2
            pan_with({pygame.K_d}, 0.02)
            self.assertEqual(editor.scroll_x, max_scroll_x)

            editor.scroll_x = 100
            editor.scroll_y = 100
            pan_with({pygame.K_d, pygame.K_s}, 0.02)
            diagonal_distance = math.hypot(
                editor.scroll_x - 100,
                editor.scroll_y - 100,
            )
            self.assertAlmostEqual(diagonal_distance, 12)

    def test_editor_starts_without_sprites_and_loads_multiple_sheets(self):
        with tempfile.TemporaryDirectory() as directory:
            map_path = Path(directory) / "map.json"
            editor = _TilemapEditor(
                None,
                map_path,
                width=4,
                height=3,
                tile_size=16,
            )
            gui_layer = editor.build_gui()

            self.assertEqual(editor.sprites, [])
            self.assertTrue(editor.palette_empty_label.visible)
            editor.paint_at(0, 0, 1)
            self.assertEqual(editor.current_layer.data[0][0], -1)
            editor.current_layer.data[0][0] = 0
            editor.canvas.on_draw()
            editor.current_layer.data[0][0] = -1

            sheet_paths = [
                Path(directory) / "tiles-a.png",
                Path(directory) / "tiles-b.png",
            ]
            for path, size, color in (
                (sheet_paths[0], (32, 16), (20, 200, 80, 255)),
                (sheet_paths[1], (16, 32), (40, 80, 220, 255)),
            ):
                sheet = pygame.Surface(size, pygame.SRCALPHA)
                sheet.fill(color)
                pygame.image.save(sheet, path)

            loaded_count = editor.add_sprite_sheets(sheet_paths)
            self.assertEqual(loaded_count, 4)
            self.assertEqual(len(editor.sprites), 4)
            self.assertEqual(len(editor.palette_grid.items), 4)
            self.assertFalse(editor.palette_empty_label.visible)

            editor.select_tile(3)
            editor.paint_at(0, 0, 1)
            self.assertEqual(editor.current_layer.data[0][0], 3)

            invalid_path = Path(directory) / "missing.png"
            with self.assertRaises(OSError):
                editor.add_sprite_sheets([sheet_paths[0], invalid_path])
            self.assertEqual(len(editor.sprites), 4)

            with (
                patch.object(profile, "window", SimpleNamespace(surface=self.screen)),
                patch.object(mouse, "_pos", Vec2(0, 0)),
            ):
                gui_layer.draw()

    def test_binary_bundle_round_trips_map_and_embedded_tiles(self):
        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)
            editor.paint_at(0, 0, 1)
            editor.select_tile(1)
            editor.paint_at(1, 0, 1)
            editor.select_collision_layer()
            editor.paint_at(0, 0, 1)
            bundle_path = Path(directory) / "level.pgmap"

            self.assertTrue(editor._write_map(bundle_path))
            contents = read_binary_map(bundle_path)
            loaded_editor = _TilemapEditor(
                None,
                bundle_path,
                width=1,
                height=1,
                tile_size=8,
            )
            loaded_runtime_map = Tilemap()
            loaded_runtime_map.load(bundle_path)

        self.assertEqual(contents.width, 2)
        self.assertEqual(contents.height, 2)
        self.assertEqual(contents.tile_size, 16)
        self.assertEqual(len(contents.sprites), 2)
        self.assertEqual(loaded_editor.tile_size, 16)
        self.assertEqual(loaded_editor.current_layer.name, "ground")
        self.assertEqual(loaded_editor.map_data.map_datas[0].data[0], [0, 1])
        self.assertEqual(loaded_editor.map_data.map_datas[1].data[0][0], 1)
        self.assertEqual(len(loaded_editor.sprites), 2)
        self.assertEqual(
            loaded_editor.sprites[1].get_at((0, 0)),
            pygame.Color(40, 80, 220, 255),
        )
        self.assertEqual(len(loaded_runtime_map.map_sprite.sprites), 2)
        self.assertEqual(
            loaded_runtime_map.map_data.map_datas[0].data[0],
            [0, 1],
        )

    def test_failed_binary_reload_preserves_loaded_runtime_map(self):
        with tempfile.TemporaryDirectory() as directory:
            valid_path = Path(directory) / "level.pgmap"
            editor = self.create_editor(directory)
            editor._write_map(valid_path)
            tilemap = Tilemap()
            tilemap.load(valid_path)
            loaded_map = tilemap.map_data
            invalid_path = Path(directory) / "invalid.pgmap"
            invalid_path.write_bytes(b"not a zip archive")

            with self.assertRaisesRegex(ValueError, "Invalid binary tilemap"):
                tilemap.load(invalid_path)

        self.assertIs(tilemap.map_data, loaded_map)

    def test_binary_reader_rejects_invalid_manifest_and_truncated_layers(self):
        with tempfile.TemporaryDirectory() as directory:
            bad_manifest = Path(directory) / "bad-manifest.pgmap"
            with zipfile.ZipFile(bad_manifest, "w") as archive:
                archive.writestr(
                    "manifest.json",
                    json.dumps(
                        {
                            "format": "pygdk-tilemap",
                            "version": True,
                            "width": 1,
                            "height": 1,
                            "tile_size": 16,
                            "layer_names": [],
                            "sprite_count": 0,
                        }
                    ),
                )

            truncated_layer = Path(directory) / "truncated.pgmap"
            with zipfile.ZipFile(truncated_layer, "w") as archive:
                archive.writestr(
                    "manifest.json",
                    json.dumps(
                        {
                            "format": "pygdk-tilemap",
                            "version": 1,
                            "width": 2,
                            "height": 1,
                            "tile_size": 16,
                            "layer_names": ["ground"],
                            "sprite_count": 0,
                        }
                    ),
                )
                archive.writestr("layers/0000.bin", b"\x00\x00\x00\x00")

            with self.assertRaisesRegex(ValueError, "unsupported format"):
                read_binary_map(bad_manifest)
            with self.assertRaisesRegex(ValueError, "invalid byte length"):
                read_binary_map(truncated_layer)

    def test_stroke_interpolates_skipped_cells(self):
        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)
            editor.new_level(4, 4)
            editor.build_gui()
            canvas = editor.canvas
            assert canvas is not None
            with patch.object(
                canvas,
                "_cell_at_mouse",
                side_effect=[(0, 0), (3, 2)],
            ):
                canvas._apply_pointer_action(1)
                canvas._apply_pointer_action(1)

            expected_cells = list(rasterize_line((0, 0), (3, 2)))

        self.assertEqual(expected_cells[0], (0, 0))
        self.assertEqual(expected_cells[-1], (3, 2))
        self.assertTrue(
            all(editor.current_layer.data[y][x] == 0 for x, y in expected_cells)
        )

    def test_separate_clicks_do_not_join_into_a_stroke(self):
        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)
            editor.new_level(4, 4)
            editor.build_gui()
            canvas = editor.canvas
            assert canvas is not None
            with patch.object(
                canvas,
                "_cell_at_mouse",
                side_effect=[(0, 0), (3, 3)],
            ):
                canvas._on_left_click()
                canvas._on_left_click()

        self.assertEqual(editor.current_layer.data[0][0], 0)
        self.assertEqual(editor.current_layer.data[3][3], 0)
        self.assertEqual(editor.current_layer.data[1][1], -1)

    def test_flood_fill_is_four_connected_and_marks_map_dirty(self):
        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)
            editor.new_level(2, 2)
            editor.current_layer.data = [[0, 1], [1, 0]]
            editor.select_tile(1)

            changed = editor.fill_at(0, 0, 1)

        self.assertEqual(changed, 1)
        self.assertEqual(editor.current_layer.data, [[1, 1], [1, 0]])
        self.assertTrue(editor.is_dirty)

    def test_zoom_keeps_cursor_map_position_anchored(self):
        with tempfile.TemporaryDirectory() as directory:
            editor = self.create_editor(directory)
            editor.new_level(80, 60)
            editor.build_gui()
            canvas = editor.canvas
            assert canvas is not None
            editor.scroll_x = 100
            editor.scroll_y = 80
            point = Vec2(120, 90)
            map_point_before = (
                (editor.scroll_x + point.x) / editor.tile_size,
                (editor.scroll_y + point.y) / editor.tile_size,
            )

            canvas.zoom_at(2.0, point)
            map_point_after = (
                (editor.scroll_x + point.x) / (editor.tile_size * editor.zoom),
                (editor.scroll_y + point.y) / (editor.tile_size * editor.zoom),
            )

        self.assertEqual(editor.zoom, 2.0)
        self.assertAlmostEqual(map_point_before[0], map_point_after[0])
        self.assertAlmostEqual(map_point_before[1], map_point_after[1])

    def test_editor_entry_points_do_not_require_a_sprite_sheet(self):
        with patch("pygdk.Editor.open_editor") as open_editor:
            GDK.open_tilemap_editor()
        open_editor.assert_called_once_with(
            None,
            "map.pgmap",
            width=20,
            height=15,
            tile_size=profile.sprite_size,
            sprite_padding=0,
            offset_x=0,
            offset_y=0,
        )

        with (
            patch.object(sys, "argv", ["pygdk-editor"]),
            patch("pygdk.Editor.editor.open_editor") as cli_open_editor,
        ):
            from pygdk.Editor.editor import main

            main()
        self.assertIsNone(cli_open_editor.call_args.args[0])

    def test_runtime_draw_skips_empty_cells(self):
        tilemap = Tilemap()
        tilemap.map_data = MapData(1, 1, [MapLayer("ground", [[-1]])])
        tilemap._Tilemap__loaded = True

        with (
            patch.object(profile, "window", object()),
            patch.object(profile, "sprite_size", 16),
        ):
            tilemap.draw(0, 0)


if __name__ == "__main__":
    unittest.main()
