from collections.abc import Callable as _Callable
from collections.abc import Sequence as _Sequence

import pygame as _pg

from .. import animator as _animator
from .. import profile as _profile
from .. import sprite as _sprite
from ..base import *
from . import attachments as _attachments
from . import base as _base
from . import collider as _collider


class Entity(_base.EntityBase):
    def __init__(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        movement_model: _attachments.MovementModelBase,
        sprite: _sprite.Sprite,
        animator: _animator.EAnimator | None = None,
        collider: _Sequence[_collider.Collider] = (),
        callback_col_enter: _Callable | None = None,
        callback_col_stay: _Callable | None = None,
        callback_col_leave: _Callable | None = None,
        sprite_anchor: Anchor = Anchor.CENTER,
    ) -> None:
        super().__init__(
            x,
            y,
            width,
            height,
            movement_model,
            collider,
            callback_col_enter,
            callback_col_stay,
            callback_col_leave,
        )
        self.sprite = sprite
        self.animator = animator
        self.sprite_anchor = sprite_anchor

    def update(self):
        if self.is_killed:
            return

        self.on_update()
        super().update()
        if self.animator:
            self.animator.update()
        self.on_late_update()

    def on_update(self) -> None:
        """Called before updating the entity."""

    def on_late_update(self) -> None:
        """Called after updating the entity."""

    def draw(self, view_position: Vec2):
        if self.is_killed:
            return

        super().draw(view_position)

        screen_pos = self.pos - view_position

        self.sprite.draw(
            self.animator.get_index() if self.animator else 0,
            # *(self.pos - view_position),
            round(screen_pos.x),
            round(screen_pos.y),
            anchor=self.sprite_anchor,
        )

        if self.colliders and _profile.is_show_colliders:
            collider_rect = self.get_rect().move(
                round(-view_position.x),
                round(-view_position.y),
            )
            _pg.draw.rect(
                _profile.window.surface,  # pyright: ignore
                (255, 255, 255),
                collider_rect,
                1,
            )
