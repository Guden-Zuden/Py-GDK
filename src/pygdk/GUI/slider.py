import pygame as _pg
from abc import abstractmethod
from decimal import Decimal, ROUND_HALF_EVEN
from typing import (
    Callable as _Callable,
)
from functools import (
    wraps as _wraps,
)

from logging import getLogger as _getLogger
logger = _getLogger(__name__)

from ..base import *
from . import base as _base
from .. import event as _event
from .. import animator as _animator
from .. import profile as _profile

class SliderBase(_base.Element, _event.EventObject):
    def __init__(
        self,
        u: float,
        v: float,
        surface_width: float,
        surface_height: float,
        track_width: float,
        track_length: float,
        handle_radius: float,
        min_value: float | int,
        max_value: float | int,
        step_value: float | int,
        value: float,
        *,
        track_color: Color | None = None,
        handle_color: Color | None = None,
        padding: Padding | None = None,
        border: Border | None = None,
        animator: _animator.GAnimator | None = None,
        feedback_option: FeedbackOption | None = None,
        anchor: Anchor = Anchor.CENTER,
    ) -> None:
        super().__init__(
            u=u,
            v=v,
            width=surface_width,
            height=surface_height,
            padding=padding,
            border=border,
            animator=animator,
            feedback_option=feedback_option,
            anchor=anchor,
        )

        self._track_width = track_width
        self._track_length = track_length
        self._handle_radius = handle_radius
        self._min_value = min_value
        self._max_value = max_value
        self._step_value = step_value
        self._value = value

        if track_color:
            self.track_color = track_color
        else:
            self.track_color = _profile.default_slider_track_color
        if handle_color:
            self.handle_color = handle_color
        else:
            self.handle_color = _profile.default_slider_handle_color

        self._is_grabbing = False

        self.callback_value_changed: _Callable[[int | float], None] | None = None

        @self.OnPressed()
        def on_pressed():
            self._is_grabbing = True

            self.change_value_by_mouse(_event.DummyEvent(pos=_event.mouse.get_pos().tuple))

        @self.OnClicked()
        def on_clicked():
            self._is_grabbing = False

        @self.OnMousewheelScroll()
        def on_mousewheelscroll(e: _event.Event):
            value = Decimal(str(self._value)) + (
                Decimal(str(self._step_value)) * Decimal(str(e.y))
            )
            self.set_value(self._snap_to_step(value))

    def set_value(self, value: float):
        self.set_dirty()
        self._value = value
        if self._value < self._min_value:
            self._value = self._min_value
        elif self._value > self._max_value:
            self._value = self._max_value

        if self.callback_value_changed is not None:
            self.callback_value_changed(self._value)

    def _snap_to_step(self, value: int | float | Decimal) -> float:
        if self._step_value <= 0:
            return float(value)

        minimum = Decimal(str(self._min_value))
        step = Decimal(str(self._step_value))
        steps = (
            (Decimal(str(value)) - minimum) / step
        ).quantize(Decimal("1"), rounding=ROUND_HALF_EVEN)
        return float(minimum + steps * step)

    @_event.OnMousemove()
    def on_mousemove(self, e: _event.Event):
        self.change_value_by_mouse(e)

    @_event.OnMousebuttonUp(_event.mouse.left)
    def on_mousebuttonup(self, e: _event.Event):
        self._is_grabbing = False

    @abstractmethod
    def change_value_by_mouse(self, e: _event.Event):
        raise NotImplementedError

    # event callback decorators
    def OnValueChanged(self):
        def decorator(func: _Callable):
            @_wraps(func)
            def wrapper(*args, **kwargs):
                logger.debug("OnValueChanged executed: %s", self)
                return func(*args, **kwargs)

            self.callback_value_changed = wrapper
            return wrapper

        return decorator

    @property
    def value(self):
        return self._value
    @value.setter
    def value(self, v):
        self.set_value(v)
        

class HSlider(SliderBase):
    def __init__(
        self,
        u: float,
        v: float,
        track_width: float,
        track_length: float,
        handle_radius: float,
        min_value: float,
        max_value: float,
        step_value: float,
        value: float,
        *,
        padding: Padding | None = None,
        border: Border | None = None,
        animator: _base.GAnimator | None = None,
        feedback_option: FeedbackOption | None = None,
        anchor: Anchor = Anchor.CENTER,
    ) -> None:
        super().__init__(
            u=u,
            v=v,
            surface_width=track_length + handle_radius*2,
            surface_height=handle_radius*2,
            track_width=track_width,
            track_length=track_length,
            handle_radius=handle_radius,
            min_value=min_value,
            max_value=max_value,
            step_value=step_value,
            value=value,
            padding=padding,
            border=border,
            animator=animator,
            feedback_option=feedback_option,
            anchor=anchor,
        )

    def update(self) -> None:
        if not self.should_update():
            return
        super().update()


    def draw(self) -> None:
        if not self.should_draw():
            return
        super().draw()
        _pg.draw.line(
            self.surface,
            self.track_color,
            (self._handle_radius, self.size.height/2),
            (self.size.width - self._handle_radius, self.size.height/2),
            int(self._track_width)
        )

        value_percentage = (self._value - self._min_value) / (self._max_value - self._min_value)
        handle_x = self._handle_radius + self._track_length * value_percentage
        _pg.draw.circle(
            self.surface, 
            self.handle_color, 
            (handle_x, self.size.height/2),
            self._handle_radius
        )

    def change_value_by_mouse(self, e: _event.Event):
        if self._is_grabbing == False: return

        pos = Vec2(*e.pos)
        pos.x -= self.pos.x + self._handle_radius
        pos.y -= self.pos.y
        value_percentage = pos.x / self._track_length

        if pos.x < 0:
            value = self._min_value
        elif pos.x > self._track_length:
            value = self._max_value
        else:
            value = self._min_value + (
                self._max_value - self._min_value
            ) * value_percentage

        self.set_value(self._snap_to_step(value))


class VSlider(SliderBase):
    def __init__(
        self,
        u: float,
        v: float,
        track_width: float,
        track_length: float,
        handle_radius: float,
        min_value: float,
        max_value: float,
        step_value: float,
        value: float,
        *,
        padding: Padding | None = None,
        border: Border | None = None,
        animator: _base.GAnimator | None = None,
        feedback_option: FeedbackOption | None = None,
        anchor: Anchor = Anchor.CENTER,
    ) -> None:
        super().__init__(
            u=u,
            v=v,
            surface_width=handle_radius*2,
            surface_height=track_length + handle_radius*2,
            track_width=track_width,
            track_length=track_length,
            handle_radius=handle_radius,
            min_value=min_value,
            max_value=max_value,
            step_value=step_value,
            value=value,
            padding=padding,
            border=border,
            animator=animator,
            feedback_option=feedback_option,
            anchor=anchor,
        )

    def update(self) -> None:
        if not self.should_update():
            return
        super().update()


    def draw(self) -> None:
        if not self.should_draw():
            return
        super().draw()
        _pg.draw.line(
            self.surface,
            self.track_color,
            (self.size.width/2, self._handle_radius),
            (self.size.width/2, self.size.height - self._handle_radius),
            int(self._track_width)
        )

        value_percentage = (self._value - self._min_value) / (self._max_value - self._min_value)
        handle_y = (self._track_length + self._handle_radius) - self._track_length * value_percentage
        _pg.draw.circle(
            self.surface, 
            self.handle_color, 
            (self.size.width/2, handle_y),
            self._handle_radius
        )

    def change_value_by_mouse(self, e: _event.Event):
        if self._is_grabbing == False: return

        pos = Vec2(*e.pos)
        pos.x -= self.pos.x
        pos.y -= self.pos.y + self._handle_radius + self._track_length
        pos.y *= -1
        value_percentage = pos.y / self._track_length

        if pos.y < 0:
            value = self._min_value
        elif pos.y > self._track_length:
            value = self._max_value
        else:
            value = self._min_value + (
                self._max_value - self._min_value
            ) * value_percentage

        self.set_value(self._snap_to_step(value))