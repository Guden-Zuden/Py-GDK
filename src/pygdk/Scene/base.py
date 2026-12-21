from typing import TYPE_CHECKING

from .. import time as _time
from ..base import *
from ..time import Timer as _Timer
from . import attachments as _attachments

if TYPE_CHECKING:
    from . import collider as _collider

from collections.abc import Callable as _Callable
from collections.abc import Sequence as _Sequence
from functools import wraps as _wraps
from logging import getLogger as _getLogger

import pygame as _pg

logger = _getLogger(__name__)


class EntityBase:
    def __init__(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        movement_model: _attachments.MovementModelBase | None = None,
        colliders: _Sequence[_collider.Collider] = (),
        callback_col_enter: _Callable[[EntityBase], None] | None = None,
        callback_col_stay: _Callable[[EntityBase], None] | None = None,
        callback_col_leave: _Callable[[EntityBase], None] | None = None,
    ) -> None:
        self._timer = _Timer()
        self._killed = False
        self.pos = Vec2(x, y)
        self.velocity = Vec2(0, 0)

        self.size = Vec2(width, height)
        if movement_model:
            self.movement_model = movement_model
        else:
            self.movement_model = _attachments.MovementModelMob(0, 0, 0)

        self.colliders: list[_collider.Collider] = list(colliders)

        self.callback_col_enter: _Callable[[EntityBase], None] | None = (
            callback_col_enter
        )
        self.callback_col_stay: _Callable[[EntityBase], None] | None = (
            callback_col_stay
        )
        self.callback_col_exit: _Callable[[EntityBase], None] | None = (
            callback_col_leave
        )

    @property
    def is_killed(self) -> bool:
        return self._killed

    @property
    def is_alive(self) -> bool:
        return not self._killed

    @property
    def killed(self) -> bool:
        return self._killed

    def kill(self) -> None:
        """Stop this entity and remove it from its scene and colliders."""
        if self._killed:
            return

        self._killed = True
        for collider in self.colliders:
            collider.enabled = False

    def update(self):
        if self._killed:
            return

        self._timer.update()

        if self.movement_model:
            # self.movement_model.velocity = self.velocity
            self.movement_model.update()
            vel = self.movement_model.velocity
            vel = self.movement_model.velocity.normalized * min(
                vel.distance(), self.movement_model.max_speed
            )
            if not self.colliders:
                self.pos.x += vel.x * _time.dt
                self.pos.y += vel.y * _time.dt

        self._timer.reset()

    def draw(self, view_position: Vec2):
        pass

    def get_rect(self) -> _pg.Rect:
        if self.colliders is None:
            raise Exception("No collider")

        return _pg.Rect(
            self.pos.x - self.size.width / 2,
            self.pos.y - self.size.height / 2,
            self.size.width,
            self.size.height,
        )

    def make_collision(self, type: _collider.ColliderType) -> _collider.Collider:
        """
        #### Description
            Create a collider for this entity and return it.

        #### Parameters
            type (ColliderType): The type of collider to create.
                - `SOLID`: Collides with other solid colliders.
                - `TRIGGER`: Detects collisions without physical collision resolution.

        #### Returns
            collider: The created collider
        """
        from . import collider as _collider

        collider = _collider.Collider(self, type)
        self.colliders.append(collider)
        return collider

    def OnEnter(self):
        """
        #### Description
            Register a callback that is invoked when this entity starts colliding
            with another entity.

        #### Parameters
            other (EntityBase): The entity that this entity starts colliding with.
        """

        def decorator(func: _Callable):
            @_wraps(func)
            def wrapper(other: EntityBase):
                logger.debug("OnEnter executed: %s", self)
                return func(other)

            self.callback_col_enter = wrapper
            return wrapper

        return decorator

    def OnStay(self):
        """
        #### Description
            Register a callback that is invoked when this entity is colliding
            with another entity.

        #### Parameters
            other (EntityBase): The entity that this entity is colliding with.
        """

        def decorator(func: _Callable):
            @_wraps(func)
            def wrapper(other: EntityBase):
                logger.debug("OnStay executed: %s", self)
                return func(other)

            self.callback_col_stay = wrapper
            return wrapper

        return decorator

    def OnExit(self):
        """
        #### Description
            Register a callback that is invoked when this entity ends colliding
            with another entity.

        #### Parameters
            other (EntityBase): The entity that this entity ends colliding with.
        """

        def decorator(func: _Callable):
            @_wraps(func)
            def wrapper(other: EntityBase):
                logger.debug("OnExit executed: %s", self)
                return func(other)

            self.callback_col_exit = wrapper
            return wrapper

        return decorator


__all__ = [
    "EntityBase",
]
