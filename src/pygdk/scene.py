from typing import ClassVar as _ClassVar
from typing import cast as _cast

from . import Scene as _Scene
from . import event as _event
from . import profile
from .base import *
from .exceptions import *
from .time import BenchMark as _BenchMark


class Scene:
    PERMISSIONS: tuple[type[_Scene.EntityBase], ...] = (_Scene.EntityBase,)

    def __init__(self, tilemap: _Scene.Tilemap | None = None) -> None:
        from .Scene.camera import Camera

        self.current_camera: Camera | None = None
        self.view_position = Vec2(0, 0)

        self._tilemap = tilemap
        self._camera_stack: dict[str, Camera] = {}
        self._entity_stack: list[_Scene.EntityBase] = []

        self.col_manager = _Scene.collider.CollisionManager(tilemap)

    def attach(self, *entities: _Scene.EntityBase) -> None:
        from .Scene.camera import Camera

        entity_ids = {id(entity) for entity in self._entity_stack}
        camera_names = dict(self._camera_stack)
        entities_to_add: list[_Scene.EntityBase] = []
        cameras_to_add: list[Camera] = []

        for entity in entities:
            if not isinstance(entity, self.PERMISSIONS):
                raise AttachPermissionError(entity, self)
            if isinstance(entity, Camera):
                if not isinstance(entity.name, str) or not entity.name.strip():
                    raise ValueError("Camera name must be a non-empty string.")
                existing = camera_names.get(entity.name)
                if existing is not None and existing is not entity:
                    raise ValueError(
                        f"Camera name {entity.name!r} is already attached."
                    )
                camera_names[entity.name] = entity
                if existing is None:
                    cameras_to_add.append(entity)
            elif id(entity) not in entity_ids:
                entities_to_add.append(entity)
                entity_ids.add(id(entity))

        self._camera_stack.update((camera.name, camera) for camera in cameras_to_add)
        self._entity_stack.extend(entities_to_add)

    def set_camera(self, name: str) -> None:
        try:
            camera = self._camera_stack[name]
        except KeyError as error:
            raise KeyError(f"Camera {name!r} is not attached to this scene.") from error
        self.current_camera = camera

    def set_tilemap(self, tilemap: _Scene.Tilemap) -> None:
        self._tilemap = tilemap
        self.col_manager.tilemap_collider.tilemap = tilemap

    def update(self) -> None:
        with _BenchMark(f"{self}.update()"):
            if self._tilemap:
                self._tilemap.update()

            for entity in reversed(self._entity_stack):
                with _BenchMark(f"{entity}.update()"):
                    entity.update()

            self.col_manager.update()

            if self.current_camera:
                self.current_camera.update()

    def draw(self) -> None:
        camera = self.current_camera
        if camera is not None:
            window = profile.window
            if window is None:
                raise RuntimeError(
                    "A window must be initialized before drawing a scene with a camera."
                )
            _view_position = (
                _cast(Vec2, camera.pos)
                - Vec2(window.surface_width, window.surface_height) / 2
            )
        else:
            _view_position = Vec2(0, 0)
        with _BenchMark(f"{self}.draw()"):
            if self._tilemap:
                self._tilemap.draw(*_view_position)
            for entity in self._entity_stack:
                entity.draw(_view_position)
            if camera is not None:
                camera.draw(_view_position)


class SceneObject(Scene, _event.EventObject):
    """Not implemented."""


class SceneManager:
    current_scene: _ClassVar[Scene | None] = None
    scene_stack: _ClassVar[dict[str, Scene]] = {}

    @staticmethod
    def push_scene(scene_name: str, scene: Scene) -> None:
        if not isinstance(scene_name, str) or not scene_name.strip():
            raise ValueError("Scene name must be a non-empty string.")
        if not isinstance(scene, Scene):
            raise TypeError("scene must be a Scene instance.")
        if scene_name in SceneManager.scene_stack:
            raise ValueError(f"Duplicate scene name: {scene_name!r}.")
        SceneManager.scene_stack[scene_name] = scene
        if SceneManager.current_scene is None:
            SceneManager.current_scene = scene

    @staticmethod
    def change_scene(scene_name: str) -> None:
        try:
            scene = SceneManager.scene_stack[scene_name]
        except KeyError as error:
            raise KeyError(f"Unknown scene: {scene_name!r}.") from error
        SceneManager.current_scene = scene

    @staticmethod
    def update() -> None:
        scene = SceneManager.current_scene
        if scene is not None:
            scene.update()

    @staticmethod
    def draw() -> None:
        scene = SceneManager.current_scene
        if scene is not None:
            scene.draw()
