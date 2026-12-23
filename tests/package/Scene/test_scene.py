import os
import unittest
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from pygdk import profile
from pygdk.base import Anchor, Vec2
from pygdk.exceptions import AttachPermissionError
from pygdk.Scene import Camera, Collider, Entity, EntityBase, MovementModelMob, Tilemap
from pygdk.scene import Scene, SceneManager


class TestScene(unittest.TestCase):
    def test_entity_sprite_anchor_defaults_to_center(self):
        sprite = Mock()
        entity = Entity(
            10,
            20,
            32,
            32,
            MovementModelMob(0, 0, 0),
            sprite,
        )

        entity.draw(Vec2())

        sprite.draw.assert_called_once_with(0, 10, 20, anchor=Anchor.CENTER)

    def test_entity_uses_configured_sprite_anchor(self):
        sprite = Mock()
        entity = Entity(
            10,
            20,
            32,
            32,
            MovementModelMob(0, 0, 0),
            sprite,
            sprite_anchor=Anchor.BOTTOM,
        )

        entity.draw(Vec2())

        sprite.draw.assert_called_once_with(0, 10, 20, anchor=Anchor.BOTTOM)

    def test_entity_on_update_runs_before_movement_model_update(self):
        events = []

        class MovementProbe(MovementModelMob):
            def update(self):
                events.append("movement")

        class EntityProbe(Entity):
            def on_update(self):
                events.append("on_update")

        entity = EntityProbe(
            0,
            0,
            10,
            10,
            MovementProbe(0, 0, 0),
            Mock(),
        )

        entity.update()

        self.assertEqual(events, ["on_update", "movement"])

    def test_entity_kill_marks_entity_dead_and_removes_it_from_scene(self):
        scene = Scene()
        entity = EntityBase(0, 0, 10, 10)
        scene.attach(entity)

        entity.kill()

        self.assertTrue(entity.is_killed)
        self.assertFalse(entity.is_alive)

        scene.update()

        self.assertEqual(scene._entity_stack, [])

    def test_attach_entity_is_idempotent(self):
        scene = Scene()
        entity = EntityBase(0, 0, 10, 10)

        scene.attach(entity, entity)

        self.assertEqual(scene._entity_stack, [entity])

    def test_attach_rejects_collider_directly(self):
        scene = Scene()
        entity = EntityBase(0, 0, 10, 10)
        collider = Collider(entity)

        with self.assertRaises(AttachPermissionError):
            scene.attach(entity, collider)  # type: ignore[arg-type]

        self.assertEqual(scene._entity_stack, [])

    def test_camera_names_are_unique_and_camera_must_be_attached(self):
        scene = Scene()
        window = SimpleNamespace(surface=pygame.Surface((320, 240)))
        with patch.object(profile, "window", window):
            first = Camera("main", 0, 0)
            duplicate = Camera("main", 10, 10)
            another = Camera("secondary", 20, 20)

        with self.assertRaisesRegex(KeyError, "not attached"):
            scene.set_camera("main")

        scene.attach(first)
        scene.set_camera("main")
        self.assertIs(scene.current_camera, first)

        with self.assertRaisesRegex(ValueError, "Camera name"):
            scene.attach(another, duplicate)

        self.assertIs(scene._camera_stack["main"], first)
        self.assertNotIn("secondary", scene._camera_stack)

        scene.attach(first, first)
        self.assertEqual(len(scene._camera_stack), 1)

    def test_tilemap_constructor_and_replacement_update_collision_manager(self):
        initial_tilemap = Tilemap()
        scene = Scene(initial_tilemap)
        self.assertIs(
            scene.col_manager.tilemap_collider.tilemap,
            initial_tilemap,
        )

        tilemap = Tilemap()
        scene.set_tilemap(tilemap)
        self.assertIs(scene._tilemap, tilemap)
        self.assertIs(scene.col_manager.tilemap_collider.tilemap, tilemap)

    def test_update_visits_scene_components_in_defined_order(self):
        events = []

        class TilemapProbe(Tilemap):
            def __init__(self):
                super().__init__()

            def update(self):
                events.append("tilemap")

        class EntityProbe(EntityBase):
            def __init__(self, name):
                super().__init__(0, 0, 10, 10)
                self.name = name

            def update(self):
                events.append(self.name)

        class CameraProbe(Camera):
            def __init__(self):
                super().__init__("main", 0, 0)

            def update(self):
                events.append("camera")

        scene = Scene()
        scene._tilemap = TilemapProbe()
        scene._entity_stack = [
            EntityProbe("first entity"),
            EntityProbe("second entity"),
        ]
        with patch.object(
            profile,
            "window",
            SimpleNamespace(surface=pygame.Surface((320, 240))),
        ):
            scene.current_camera = CameraProbe()

        with (
            patch("pygdk.scene._BenchMark", side_effect=lambda *_: nullcontext()),
            patch.object(
                scene.col_manager,
                "update",
                side_effect=lambda: events.append("collision manager"),
            ),
        ):
            scene.update()

        self.assertEqual(
            events,
            [
                "tilemap",
                "second entity",
                "first entity",
                "collision manager",
                "camera",
            ],
        )

    def test_draw_uses_camera_view_and_draws_in_layer_order(self):
        events = []

        class TilemapProbe(Tilemap):
            def __init__(self):
                super().__init__()

            def draw(self, offset_x, offset_y):
                events.append(("tilemap", (offset_x, offset_y)))

        class EntityProbe(EntityBase):
            def __init__(self, name):
                super().__init__(0, 0, 10, 10)
                self.name = name

            def draw(self, view_position):
                events.append((self.name, view_position.tuple))

        class CameraProbe(Camera):
            def __init__(self):
                super().__init__("main", 100, 80)

            def draw(self, view_position):
                events.append(("camera", view_position.tuple))

        scene = Scene()
        scene._tilemap = TilemapProbe()
        scene._entity_stack = [
            EntityProbe("first entity"),
            EntityProbe("second entity"),
        ]
        window = SimpleNamespace(
            surface=pygame.Surface((640, 480)),
            surface_width=640,
            surface_height=480,
        )

        with (
            patch.object(profile, "window", window),
            patch("pygdk.scene._BenchMark", side_effect=lambda *_: nullcontext()),
        ):
            scene.current_camera = CameraProbe()
            scene.draw()

        expected_view_position = (-220, -160)
        self.assertEqual(
            events,
            [
                ("tilemap", expected_view_position),
                ("first entity", expected_view_position),
                ("second entity", expected_view_position),
                ("camera", expected_view_position),
            ],
        )

    def test_draw_with_camera_requires_initialized_window(self):
        scene = Scene()
        with (
            patch.object(
                profile,
                "window",
                SimpleNamespace(surface=pygame.Surface((320, 240))),
            ),
        ):
            scene.current_camera = Camera("main", 0, 0)
        with (
            patch.object(profile, "window", None),
            self.assertRaisesRegex(RuntimeError, "window must be initialized"),
        ):
            scene.draw()


class TestSceneManager(unittest.TestCase):
    def test_duplicate_registration_does_not_change_current_scene(self):
        current = Scene()
        replacement = Scene()
        with (
            patch.object(SceneManager, "scene_stack", {"main": current}),
            patch.object(SceneManager, "current_scene", None),
        ):
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                SceneManager.push_scene("main", replacement)

            self.assertIsNone(SceneManager.current_scene)
            self.assertIs(SceneManager.scene_stack["main"], current)

    def test_first_registered_scene_becomes_active_and_can_be_changed(self):
        first = Scene()
        second = Scene()
        with (
            patch.object(SceneManager, "scene_stack", {}),
            patch.object(SceneManager, "current_scene", None),
        ):
            SceneManager.push_scene("first", first)
            SceneManager.push_scene("second", second)
            self.assertIs(SceneManager.current_scene, first)

            SceneManager.change_scene("second")

            self.assertIs(SceneManager.current_scene, second)

    def test_unknown_scene_change_raises_key_error(self):
        current = Scene()
        with (
            patch.object(SceneManager, "scene_stack", {}),
            patch.object(SceneManager, "current_scene", current),
        ):
            self.assertRaisesRegex(
                KeyError,
                "Unknown",
                SceneManager.change_scene,
                "missing",
            )
            self.assertIs(SceneManager.current_scene, current)

    def test_registration_validates_name_and_scene_type(self):
        with (
            patch.object(SceneManager, "scene_stack", {}),
            patch.object(SceneManager, "current_scene", None),
        ):
            with self.assertRaisesRegex(ValueError, "non-empty"):
                SceneManager.push_scene("  ", Scene())
            with self.assertRaisesRegex(TypeError, "Scene instance"):
                SceneManager.push_scene("main", object())  # type: ignore[arg-type]

            self.assertEqual(SceneManager.scene_stack, {})
            self.assertIsNone(SceneManager.current_scene)

    def test_update_and_draw_only_dispatch_to_the_active_scene(self):
        active_scene = Mock()
        with patch.object(SceneManager, "current_scene", active_scene):
            SceneManager.update()
            SceneManager.draw()

        active_scene.update.assert_called_once_with()
        active_scene.draw.assert_called_once_with()

        with patch.object(SceneManager, "current_scene", None):
            SceneManager.update()
            SceneManager.draw()


if __name__ == "__main__":
    unittest.main()
