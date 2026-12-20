
import pygame as _pg

from .. import animator as _animator
from .. import profile as _profile
from ..base import *
from . import base as _base


class Box(_base.Element):
    def __init__(
        self,
        u: float,
        v: float,
        width: float,
        height: float,
        *,
        color: gdk_color,
        padding: Padding | None = None,
        border: Border | None = None,
        animator: _animator.GAnimator | None = None,
    ) -> None:
        if padding is None:
            padding = _profile.default_padding
        if border is None:
            border = _profile.default_border
        super().__init__(
            u, v, width, height, padding=padding, border=border, animator=animator
        )
        self.color = color if type(color) is Color else Color(*color)

    def update(self):
        if not self.should_update():
            return
        super().update()

    def draw(self) -> None:
        if not self.should_draw():
            return
        super().draw()

        _pg.draw.rect(self.surface, self.color, self.surface.get_rect())
        self.reset_dirty()

    def set_color(self, color: gdk_color):
        self.color = color
