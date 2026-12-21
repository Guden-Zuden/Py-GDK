import json
import tempfile
import unittest
from pathlib import Path

from pygdk.Scene.tilemap import Tilemap


class TestTilemapData(unittest.TestCase):
    def write_json(self, directory: str, content: str) -> Path:
        path = Path(directory) / "map.json"
        path.write_text(content, encoding="utf-8")
        return path

    def test_load_accepts_rectangular_layers_and_collision_data(self):
        data = {
            "width": 2,
            "height": 1,
            "layers": [
                {"name": "ground", "data": [[-1, 0]]},
                {"name": "collision", "data": [[0, 1]]},
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_json(directory, json.dumps(data))
            tilemap = Tilemap()

            tilemap.load(path)

        assert tilemap.map_data is not None
        self.assertEqual((tilemap.map_data.width, tilemap.map_data.height), (2, 1))
        self.assertEqual(tilemap.map_data.map_datas[0].data, [[-1, 0]])
        self.assertEqual(tilemap.collision_data, [[0, 1]])

    def test_load_rejects_invalid_map_shapes_and_tile_values(self):
        invalid_maps = [
            {"width": 0, "height": 1, "layers": []},
            {"width": True, "height": 1, "layers": []},
            {"width": 1, "height": 1, "layers": {}},
            {
                "width": 2,
                "height": 1,
                "layers": [{"name": "ground", "data": [[0]]}],
            },
            {
                "width": 1,
                "height": 1,
                "layers": [{"name": "ground", "data": [[-2]]}],
            },
            {
                "width": 1,
                "height": 1,
                "layers": [{"name": "ground", "data": [[False]]}],
            },
            {
                "width": 1,
                "height": 1,
                "layers": [
                    {"name": "ground", "data": [[0]]},
                    {"name": "ground", "data": [[0]]},
                ],
            },
        ]

        with tempfile.TemporaryDirectory() as directory:
            tilemap = Tilemap()
            for index, data in enumerate(invalid_maps):
                with self.subTest(data=data):
                    path = Path(directory) / f"map-{index}.json"
                    path.write_text(json.dumps(data), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "Invalid tilemap data"):
                        tilemap.load(path)
                    self.assertIsNone(tilemap.map_data)

    def test_load_rejects_invalid_json_and_duplicate_object_keys(self):
        invalid_json = ("{invalid", '{"width": 1, "width": 2}')
        with tempfile.TemporaryDirectory() as directory:
            tilemap = Tilemap()
            for index, content in enumerate(invalid_json):
                with self.subTest(content=content):
                    path = Path(directory) / f"map-{index}.json"
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "Invalid tilemap JSON"):
                        tilemap.load(path)

    def test_failed_reload_preserves_previously_loaded_map(self):
        valid = {
            "width": 1,
            "height": 1,
            "layers": [{"name": "ground", "data": [[0]]}],
        }
        invalid = {"width": 1, "height": 1, "layers": [{"name": "ground", "data": []}]}
        with tempfile.TemporaryDirectory() as directory:
            tilemap = Tilemap()
            tilemap.load(self.write_json(directory, json.dumps(valid)))
            loaded_map = tilemap.map_data

            with self.assertRaises(ValueError):
                tilemap.load(self.write_json(directory, json.dumps(invalid)))

        self.assertIs(tilemap.map_data, loaded_map)


if __name__ == "__main__":
    unittest.main()
