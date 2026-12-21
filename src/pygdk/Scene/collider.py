
import pygame as _pg

from .. import profile as _profile
from .. import time as _time
from ..base import *
from . import base as _base
from . import tilemap as _tilemap


class Collider:
    """
    #### Description
        This class provides the connection to entity data.
    #### Parameters
        - `entity`: To get the data.
        - `collider_type`: There are types: SOLID, TRIGGER.
        - `enabled`: Whether enables colliding.
    """

    def __init__(
        self, entity: _base.EntityBase, collider_type=ColliderType.SOLID
    ) -> None:
        self.entity = entity
        self.collider_type = collider_type
        self.enabled = True

        self._moved = False  # flag (not to move multiple time in same frame.)

    @property
    def x(self):
        return self.entity.pos.x

    @x.setter
    def x(self, value: float):
        self.entity.pos.x = value

    @property
    def y(self):
        return self.entity.pos.y

    @y.setter
    def y(self, value: float):
        self.entity.pos.y = value

    @property
    def width(self):
        return self.entity.size.width

    @property
    def height(self):
        return self.entity.size.height

    @property
    def rect(self):
        return self.entity.get_rect()


class TilemapCollider:
    """Resolves solid entity colliders against non-zero collision-map tiles."""

    def __init__(self, tilemap: _tilemap.Tilemap | None = None):
        self.tilemap = tilemap

    def resolve_axis(self, collider: Collider, axis: str) -> bool:
        tilemap = self.tilemap
        if tilemap is None or not tilemap.collision_data:
            return False

        rect = collider.rect
        tile_size = _profile.sprite_size
        if tile_size <= 0:
            raise ValueError("sprite_size must be positive for tilemap collision.")

        start_x = max(0, rect.left // tile_size)
        end_x = (rect.right - 1) // tile_size
        start_y = max(0, rect.top // tile_size)
        end_y = min(
            len(tilemap.collision_data) - 1,
            (rect.bottom - 1) // tile_size,
        )

        collisions: list[_pg.Rect] = []
        for tile_y in range(start_y, end_y + 1):
            row = tilemap.collision_data[tile_y]
            for tile_x in range(start_x, min(end_x, len(row) - 1) + 1):
                if row[tile_x] > 0:
                    tile_rect = _pg.Rect(
                        tile_x * tile_size,
                        tile_y * tile_size,
                        tile_size,
                        tile_size,
                    )
                    if rect.colliderect(tile_rect):
                        collisions.append(tile_rect)

        if not collisions:
            return False

        entity = collider.entity
        velocity = entity.movement_model.velocity
        if axis == "x":
            if velocity.x > 0:
                entity.pos.x -= rect.right - min(tile.left for tile in collisions)
            elif velocity.x < 0:
                entity.pos.x += max(tile.right for tile in collisions) - rect.left
            velocity.x = 0
        else:
            if velocity.y > 0:
                entity.pos.y -= rect.bottom - min(tile.top for tile in collisions)
            elif velocity.y < 0:
                entity.pos.y += max(tile.bottom for tile in collisions) - rect.top
            velocity.y = 0
        return True


# Collision Detector: detect overlapping entity
class Detector:
    """Detect colliding."""

    @staticmethod
    def detect(current_col: Collider, other_col: Collider):
        return current_col.rect.colliderect(other_col.rect)


# Collision Resolver
class Resolver:
    """Resolve collisions."""

    @staticmethod
    def resolve(
        current_col: Collider,
        other_cols: list[Collider],
        dt: float,
        tilemap_collider: TilemapCollider | None = None,
    ):
        if not current_col.enabled:
            return

        if current_col.collider_type == ColliderType.TRIGGER:
            return

        entity = current_col.entity
        if entity is None:
            return
        velocity = entity.movement_model.velocity

        # X axis
        entity.pos.x += velocity.x * dt

        for other_col in other_cols:
            if (
                other_col is current_col
                or other_col.entity is entity
                or not other_col.enabled
            ):
                continue

            if other_col.collider_type == ColliderType.TRIGGER:
                continue

            if Detector.detect(current_col, other_col):
                if velocity.x > 0:
                    entity.pos.x -= current_col.rect.right - other_col.rect.left
                    velocity.x = 0

                elif velocity.x < 0:
                    entity.pos.x += other_col.rect.right - current_col.rect.left
                    velocity.x = 0

        if tilemap_collider is not None:
            tilemap_collider.resolve_axis(current_col, "x")

        # Y axis
        entity.pos.y += velocity.y * dt

        for other_col in other_cols:
            if (
                other_col is current_col
                or other_col.entity is entity
                or not other_col.enabled
            ):
                continue

            if other_col.collider_type == ColliderType.TRIGGER:
                continue

            if Detector.detect(current_col, other_col):
                if velocity.y > 0:
                    entity.pos.y -= current_col.rect.bottom - other_col.rect.top
                    velocity.y = 0

                elif velocity.y < 0:
                    entity.pos.y += other_col.rect.bottom - current_col.rect.top
                    velocity.y = 0

        if tilemap_collider is not None:
            tilemap_collider.resolve_axis(current_col, "y")


# Collision Layer
class CollisionLayer:
    """
    Manages a collection of colliders and handles collision detection,
    resolution, and collision event dispatching.

    Collision events (enter, stay, exit) are tracked between frames.
    Trigger colliders generate collision events without physical resolution,
    while solid colliders are processed by the collision resolver.
    """

    def __init__(self) -> None:
        self.colliders: list[Collider] = []

        self._prev_pairs: set[tuple[Collider, Collider]] = set()
        self._curr_pairs: set[tuple[Collider, Collider]] = set()

    def attach(self, *colliders: Collider) -> None:
        for collider in colliders:
            self.colliders.append(collider)

    def _collect_collision_pairs(self):
        pairs: set[tuple[Collider, Collider]] = set()  # [0] collides to [1]
        colliders: list[tuple[int, Collider, _pg.Rect]] = []
        for index, collider in enumerate(self.colliders):
            if (
                not collider.enabled
                or collider.entity is None
                or collider.entity.is_killed
            ):
                continue

            rect = collider.rect
            if rect.width > 0 and rect.height > 0:
                colliders.append((index, collider, rect))

        if len(colliders) < 2 or not any(
            collider.collider_type == ColliderType.TRIGGER
            for _, collider, _ in colliders
        ):
            return pairs

        x_span = max(rect.right for _, _, rect in colliders) - min(
            rect.left for _, _, rect in colliders
        )
        y_span = max(rect.bottom for _, _, rect in colliders) - min(
            rect.top for _, _, rect in colliders
        )
        use_x_axis = x_span >= y_span
        colliders.sort(key=lambda item: item[2].left if use_x_axis else item[2].top)

        for i, (index_a, col_a, rect_a) in enumerate(colliders):
            axis_end = rect_a.right if use_x_axis else rect_a.bottom

            for j in range(i + 1, len(colliders)):
                index_b, col_b, rect_b = colliders[j]
                axis_start = rect_b.left if use_x_axis else rect_b.top
                if axis_start >= axis_end:
                    break

                if col_a is col_b:
                    continue

                # Trigger同士、またはTriggerとSolidだけをイベント対象にする
                if (
                    col_a.collider_type != ColliderType.TRIGGER
                    and col_b.collider_type != ColliderType.TRIGGER
                ):
                    continue

                if Detector.detect(col_a, col_b):
                    if index_a < index_b:
                        pairs.add((col_a, col_b))
                    else:
                        pairs.add((col_b, col_a))

        return pairs

    def _dispatch_collision_event(self, pair: tuple[Collider, Collider], event: str):
        col_a, col_b = pair

        for current, other in ((col_a, col_b), (col_b, col_a)):
            entity = current.entity

            if entity is None:
                continue

            match event:
                case "enter":
                    callback = entity.callback_col_enter
                case "stay":
                    callback = entity.callback_col_stay
                case "exit":
                    callback = entity.callback_col_exit
                case _:
                    raise Exception("wrong event: event")

            if callback is not None:
                callback(other.entity)

    def _update_collision_events(self):
        self._curr_pairs = self._collect_collision_pairs()

        entered = self._curr_pairs - self._prev_pairs
        stayed = self._curr_pairs & self._prev_pairs
        exited = self._prev_pairs - self._curr_pairs

        for pair in entered:
            self._dispatch_collision_event(pair, "enter")

        for pair in stayed:
            self._dispatch_collision_event(pair, "stay")

        for pair in exited:
            self._dispatch_collision_event(pair, "exit")

    def solve(self, tilemap_collider: TilemapCollider | None = None):
        self._prev_pairs = self._curr_pairs

        entities: dict[_base.EntityBase, list[Collider]] = {}
        for collider in self.colliders:
            if (
                collider.enabled
                and collider.entity is not None
                and not collider.entity.is_killed
            ):
                entities.setdefault(collider.entity, []).append(collider)

        for entity, colliders in entities.items():
            solid_collider = next(
                (
                    collider
                    for collider in colliders
                    if collider.collider_type == ColliderType.SOLID
                ),
                None,
            )
            if solid_collider is None:
                velocity = entity.movement_model.velocity
                entity.pos.x += velocity.x * _time.dt
                entity.pos.y += velocity.y * _time.dt
                continue

            Resolver.resolve(
                solid_collider,
                self.colliders,
                _time.dt,
                tilemap_collider,
            )

        self._update_collision_events()


# Collision Manager Class
class CollisionManager:
    def __init__(self, tilemap: _tilemap.Tilemap | None = None) -> None:
        self.collision_layers: dict[str, CollisionLayer] = {}
        self.tilemap_collider = TilemapCollider(tilemap)

    def push(self, layer_name: str, collision_layer: CollisionLayer):
        self.collision_layers[layer_name] = collision_layer

    def update(self):
        for col_layer in self.collision_layers.values():
            col_layer.solve(self.tilemap_collider)
