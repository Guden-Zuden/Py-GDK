import sys as _sys
from collections.abc import Callable as _Callable
from dataclasses import dataclass as _dataclass
from dataclasses import field as _field
from enum import Enum as _Enum
from enum import Flag as _Flag
from enum import auto as _auto
from typing import (
    Any as _Any,
    Self as _Self,
    cast as _cast,
    TYPE_CHECKING as _TYPE_CHECKING
)

import pygame as _pygame

from . import key, mouse, profile
from .base import *

# TODO: Not complete yet. temporary.


# ===== Permissions =====
class InputPermission(_Flag):
    WASD = _auto()
    Arrows = _auto()


# ===== Global value in this file =====
pressedKeys: _pygame.key.ScancodeWrapper = _pygame.key.ScancodeWrapper()
pressedKeymods: int = 0
# pressedMousebuttons: mouse.MouseButtonData = mouse.MouseButtonData(False, False, False, False, False)
# mousePos: tuple[int, int] = (0, 0)


def _updateKeyEvents():
    global pressedKeys, pressedKeymods
    pressedKeys = _pygame.key.get_pressed()
    pressedKeymods = _pygame.key.get_mods()


def _updateMouseEvents():
    b = _pygame.mouse.get_pressed(5)
    mouse._pressedButton = mouse.MouseButtonData(b[0], b[1], b[2], b[3], b[4])


def _updateMousePos():
    assert profile.window
    mouse._pos = profile.window.get_mousePos()


# ===== Dataclasses =====
@_dataclass
class KeyEventData:
    keyData: key.KeyType
    pressed: bool
    mods: int

    def isShift(self, optional: str | None = None):
        if not self.pressed:
            return False
        if optional == "r":
            return self.mods & _pygame.KMOD_RSHIFT > 0
        if optional == "l":
            return self.mods & _pygame.KMOD_LSHIFT > 0
        return self.mods & _pygame.KMOD_SHIFT > 0

    def isCtrl(self, optional: str | None = None):
        if not self.pressed:
            return False
        if optional == "r":
            return self.mods & _pygame.KMOD_RCTRL > 0
        if optional == "l":
            return self.mods & _pygame.KMOD_LCTRL > 0
        return self.mods & _pygame.KMOD_CTRL > 0

    def isAlt(self, optional: str | None = None):
        if not self.pressed:
            return False
        if optional == "r":
            return self.mods & _pygame.KMOD_RALT > 0
        if optional == "l":
            return self.mods & _pygame.KMOD_LALT > 0
        return self.mods & _pygame.KMOD_ALT > 0


@_dataclass
class KeyModData:
    flag: int

    def isShift(self, optional: str | None = None):
        return self.flag & _pygame.KMOD_SHIFT

    def isCtrl(self, optional: str | None = None):
        return self.flag & _pygame.KMOD_CTRL

    def isAlt(self, optional: str | None = None):
        return self.flag & _pygame.KMOD_ALT


# ===== Event =====

from functools import update_wrapper as _update_wrapper


class DummyEvent:
    def __init__(self, **kwargs) -> None:
        self.propagation_stopped = False
        for k, v in kwargs.items():
            setattr(self, k, v)

    def stop_propagation(self) -> None:
        """Stop the event from propagating to subsequent event handlers."""
        self.propagation_stopped = True

    if _TYPE_CHECKING:
        def __getattr__(self, name: str) -> _Any: ...


class GDKEvent:
    def __init__(self, pygame_event: _pygame.event.Event) -> None:
        self.pygame_event = pygame_event
        self.propagation_stopped = False

    def stop_propagation(self) -> None:
        """Stop the event from propagating to subsequent event handlers."""
        self.propagation_stopped = True

    def __getattr__(self, name: str) -> _Any:
        """Forward attribute access to the underlying pygame event."""
        return getattr(self.pygame_event, name)

    # ------------------------------------------------------------------
    # General event attributes
    # ------------------------------------------------------------------

    @property
    def type(self):
        """The event type identifier. Exists for every event."""
        return self.pygame_event.type

    @property
    def dict(self):
        """A dictionary containing all event-specific attributes. Exists for every event."""
        return self.pygame_event.dict

    @property
    def window(self):
        """The pygame.Window instance associated with the event, or None if unavailable."""
        return self.pygame_event.window

    @property
    def display_index(self):
        """The index of the display associated with the event. Exists for WINDOWDISPLAYCHANGED."""
        return self.pygame_event.display_index

    # ------------------------------------------------------------------
    # Keyboard events
    # ------------------------------------------------------------------

    @property
    def key(self):
        """The key identifier. Exists for KEYDOWN and KEYUP."""
        return self.pygame_event.key

    @property
    def mod(self):
        """A bitmask representing the modifier keys held when the event occurred. Exists for KEYDOWN and KEYUP."""
        return self.pygame_event.mod

    @property
    def unicode(self):
        """The Unicode character associated with the key event, taking keyboard layout and modifiers into account. Exists for KEYDOWN and KEYUP."""
        return self.pygame_event.unicode

    @property
    def scancode(self):
        """The platform-specific physical key code. Exists for KEYDOWN and KEYUP."""
        return self.pygame_event.scancode

    # ------------------------------------------------------------------
    # Text input events
    # ------------------------------------------------------------------

    @property
    def text(self):
        """The text associated with a text input or IME composition event. Exists for TEXTINPUT and TEXTEDITING."""
        return self.pygame_event.text

    @property
    def start(self):
        """The starting position of the IME composition text, measured in UTF-8 characters. Exists for TEXTEDITING."""
        return self.pygame_event.start

    @property
    def length(self):
        """The number of UTF-8 characters being replaced in the IME composition. Exists for TEXTEDITING."""
        return self.pygame_event.length

    # ------------------------------------------------------------------
    # Mouse events
    # ------------------------------------------------------------------

    @property
    def pos(self):
        """The pointer position as an (x, y) tuple. Exists for MOUSEMOTION, MOUSEBUTTONDOWN, MOUSEBUTTONUP, and MOUSEWHEEL.

        For MOUSEWHEEL, this attribute is available with pygame-ce 2.5.8 or later.
        It may be None when the underlying SDL version does not support wheel position information.
        """
        return self.pygame_event.pos

    @property
    def rel(self):
        """The relative movement as an (x, y) tuple. Exists for MOUSEMOTION and JOYBALLMOTION."""
        return self.pygame_event.rel

    @property
    def buttons(self):
        """A tuple indicating which mouse buttons are held during MOUSEMOTION."""
        return self.pygame_event.buttons

    @property
    def button(self):
        """The identifier of the mouse, joystick, or controller button involved in the event."""
        return self.pygame_event.button

    @property
    def clicks(self):
        """The number of consecutive clicks. Exists for MOUSEBUTTONDOWN and MOUSEBUTTONUP.

        Available with pygame-ce 2.5.7 or later.
        """
        return self.pygame_event.clicks

    @property
    def touch(self):
        """Whether a mouse event was generated by a touch input device rather than a physical mouse.

        Exists for MOUSEMOTION, MOUSEBUTTONDOWN, MOUSEBUTTONUP, and MOUSEWHEEL.
        """
        return self.pygame_event.touch

    # ------------------------------------------------------------------
    # Mouse wheel events
    # ------------------------------------------------------------------

    @property
    def x(self):
        """The horizontal value associated with the event.

        Represents the horizontal scroll amount for MOUSEWHEEL,
        or the horizontal normalized position for finger and gesture events.
        """
        return self.pygame_event.x

    @property
    def y(self):
        """The vertical value associated with the event.

        Represents the vertical scroll amount for MOUSEWHEEL,
        or the vertical normalized position for finger and gesture events.
        """
        return self.pygame_event.y

    @property
    def flipped(self):
        """Whether the mouse wheel direction is inverted. Exists for MOUSEWHEEL."""
        return self.pygame_event.flipped

    @property
    def precise_x(self):
        """The precise horizontal scroll amount. Exists for MOUSEWHEEL."""
        return self.pygame_event.precise_x

    @property
    def precise_y(self):
        """The precise vertical scroll amount. Exists for MOUSEWHEEL."""
        return self.pygame_event.precise_y

        # ------------------------------------------------------------------

    # Device events
    # ------------------------------------------------------------------

    @property
    def which(self):
        """The associated input or audio device identifier.

        Exists for MOUSEWHEEL, AUDIODEVICEADDED, and AUDIODEVICEREMOVED.
        """
        return self.pygame_event.which

    # ------------------------------------------------------------------
    # Joystick and controller events
    # ------------------------------------------------------------------

    @property
    def instance_id(self):
        """The unique instance identifier of the associated joystick or controller.

        Exists for joystick and controller input events, as well as device removal events.
        """
        return self.pygame_event.instance_id

    @property
    def device_index(self):
        """The device index assigned when a joystick or controller is connected.

        Exists for JOYDEVICEADDED and CONTROLLERDEVICEADDED.
        """
        return self.pygame_event.device_index

    @property
    def axis(self):
        """The axis index involved in the event. Exists for JOYAXISMOTION and CONTROLLERAXISMOTION."""
        return self.pygame_event.axis

    @property
    def value(self):
        """The value associated with an axis or hat.

        Exists for JOYAXISMOTION, JOYHATMOTION, and CONTROLLERAXISMOTION.
        """
        return self.pygame_event.value

    @property
    def ball(self):
        """The trackball index involved in the event. Exists for JOYBALLMOTION."""
        return self.pygame_event.ball

    @property
    def hat(self):
        """The hat-switch index involved in the event. Exists for JOYHATMOTION."""
        return self.pygame_event.hat

    # ------------------------------------------------------------------
    # Touch and gesture events
    # ------------------------------------------------------------------

    @property
    def touch_id(self):
        """The identifier of the touch device. Exists for FINGERDOWN, FINGERUP, FINGERMOTION, and MULTIGESTURE."""
        return self.pygame_event.touch_id

    @property
    def finger_id(self):
        """The identifier of the finger involved in the event. Exists for FINGERDOWN, FINGERUP, and FINGERMOTION."""
        return self.pygame_event.finger_id

    @property
    def dx(self):
        """The relative horizontal finger movement. Exists for FINGERDOWN, FINGERUP, and FINGERMOTION."""
        return self.pygame_event.dx

    @property
    def dy(self):
        """The relative vertical finger movement. Exists for FINGERDOWN, FINGERUP, and FINGERMOTION."""
        return self.pygame_event.dy

    @property
    def pinched(self):
        """The amount of pinch movement detected. Exists for MULTIGESTURE."""
        return self.pygame_event.pinched

    @property
    def rotated(self):
        """The amount of rotation detected. Exists for MULTIGESTURE."""
        return self.pygame_event.rotated

    @property
    def num_fingers(self):
        """The number of fingers involved in the gesture. Exists for MULTIGESTURE."""
        return self.pygame_event.num_fingers

    # ------------------------------------------------------------------
    # File drop events
    # ------------------------------------------------------------------

    @property
    def file(self):
        """The path of the dropped file. Exists for DROPFILE."""
        return self.pygame_event.file

    # ------------------------------------------------------------------
    # Legacy application and window events
    # ------------------------------------------------------------------

    @property
    def gain(self):
        """Whether the application state was gained or lost. Exists for the legacy ACTIVEEVENT."""
        return self.pygame_event.gain

    @property
    def state(self):
        """A bitmask indicating which application state changed. Exists for the legacy ACTIVEEVENT."""
        return self.pygame_event.state

    @property
    def size(self):
        """The new window size as an (width, height) tuple. Exists for the legacy VIDEORESIZE event."""
        return self.pygame_event.size

    @property
    def w(self):
        """The new window width. Exists for the legacy VIDEORESIZE event."""
        return self.pygame_event.w

    @property
    def h(self):
        """The new window height. Exists for the legacy VIDEORESIZE event."""
        return self.pygame_event.h

    # ------------------------------------------------------------------
    # Audio device events
    # ------------------------------------------------------------------

    @property
    def iscapture(self):
        """Whether the audio device is an input/capture device. Exists for AUDIODEVICEADDED and AUDIODEVICEREMOVED."""
        return self.pygame_event.iscapture


class EventCallable:
    """Keep method metadata while exposing normal descriptor binding."""

    def __init__(self, func: _Callable[..., _Any]) -> None:
        self.owner: type | None = None
        self.name: str | None = None
        self.func = func
        _update_wrapper(self, func, updated=())

    def __set_name__(self, owner: type, name: str) -> None:
        self.owner = owner
        self.name = name

    def __get__(
        self,
        instance: _Any,
        owner: type | None = None,
    ) -> _Callable[..., _Any]:
        if instance is None:
            return self.func
        return self.func.__get__(instance, owner)

    def __call__(self, *args: _Any, **kwargs: _Any) -> _Any:
        return self.func(*args, **kwargs)


_EventDecorator = _Callable[[_Callable[..., _Any]], EventCallable]


def _event_decorator(
    register: _Callable[[EventCallable], None],
) -> _EventDecorator:
    def decorator(func: _Callable[..., _Any]) -> EventCallable:
        event_func = EventCallable(func)
        register(event_func)
        return event_func

    return decorator


def OnUpdate() -> _EventDecorator:
    return _event_decorator(EventManager.register_update)


def OnWindowResized() -> _EventDecorator:
    return _event_decorator(EventManager.register_windowresized)


def OnKeydown(key: key.KeyType) -> _EventDecorator:
    return _event_decorator(lambda func: EventManager.register_keydown(key, func))


def OnKeyup(key: key.KeyType) -> _EventDecorator:
    return _event_decorator(lambda func: EventManager.register_keyup(key, func))


def OnTextInput() -> _EventDecorator:
    return _event_decorator(lambda func: EventManager.register_textinput(func))


def OnTextEditing() -> _EventDecorator:
    return _event_decorator(lambda func: EventManager.register_textediting(func))


def OnMousemove() -> _EventDecorator:
    return _event_decorator(EventManager.register_mousemove)


def OnMousebuttonDown(button: mouse.MouseButtonType) -> _EventDecorator:
    return _event_decorator(
        lambda func: EventManager.register_mousebuttondown(button, func)
    )


def OnMousebuttonUp(button: mouse.MouseButtonType) -> _EventDecorator:
    return _event_decorator(
        lambda func: EventManager.register_mousebuttonup(button, func)
    )


def OnMousewheelScroll() -> _EventDecorator:
    return _event_decorator(EventManager.register_mousewheelscroll)


class EventType(_Flag):
    OnUpdate = _auto()
    OnWindowResized = _auto()
    OnKeydown = _auto()
    OnKeyup = _auto()
    OnTextInput = _auto()
    OnTextEditing = _auto()
    OnMousebuttonDown = _auto()
    OnMousebuttonUp = _auto()
    OnMousemove = _auto()
    OnMousewheelScroll = _auto()


class EventPhase(_Enum):
    Element = 0
    Scene = 1


_PYGAME_EVENT_TYPES: dict[int, EventType] = {
    _pygame.WINDOWRESIZED: EventType.OnWindowResized,
    _pygame.KEYDOWN: EventType.OnKeydown,
    _pygame.KEYUP: EventType.OnKeyup,
    _pygame.TEXTINPUT: EventType.OnTextInput,
    _pygame.TEXTEDITING: EventType.OnTextEditing,
    _pygame.MOUSEMOTION: EventType.OnMousemove,
    _pygame.MOUSEBUTTONDOWN: EventType.OnMousebuttonDown,
    _pygame.MOUSEBUTTONUP: EventType.OnMousebuttonUp,
    _pygame.MOUSEWHEEL: EventType.OnMousewheelScroll,
}


@_dataclass
class HandlerBase:
    func: EventCallable
    instances: list[_Any] = _field(default_factory=list, init=False)


@_dataclass
class Handler(HandlerBase):
    pass


@_dataclass
class KeyHandler(HandlerBase):
    key: int


@_dataclass
class MousebuttonHandler(HandlerBase):
    mousebutton: int


def _get_event_callable(handler: HandlerBase) -> EventCallable:
    # Read the stored descriptor itself rather than its bound-method view.
    return _cast(EventCallable, handler.__dict__["func"])


class EventObject:
    _event_phase = EventPhase.Scene

    def __new__(cls: type[_Self], *args, **kwargs) -> _Self:
        instance = super().__new__(cls)
        EventManager.link_instance(instance)
        return instance


class EventManager:
    _handlers: list[tuple[EventType, HandlerBase]] = []
    eventQueue: list[_pygame.event.Event] = []

    @staticmethod
    def _handler_key(
        event_type: EventType,
        handler: HandlerBase,
    ) -> tuple[EventType, _Callable[..., _Any], int | None]:
        event_func = _get_event_callable(handler)
        if isinstance(handler, KeyHandler):
            trigger = handler.key
        elif isinstance(handler, MousebuttonHandler):
            trigger = handler.mousebutton
        else:
            trigger = None
        return event_type, event_func.func, trigger

    @staticmethod
    def _register_handler(event_type: EventType, handler: HandlerBase) -> None:
        handler_key = EventManager._handler_key(event_type, handler)
        for existing_event_type, existing_handler in EventManager._handlers:
            if (
                existing_event_type == event_type
                and EventManager._handler_key(existing_event_type, existing_handler)
                == handler_key
            ):
                return
        EventManager._handlers.append((event_type, handler))

    @staticmethod
    def link_instance(instance: _Any) -> None:
        """Associate an object with decorated handlers declared on its class."""
        for _, handler in EventManager._handlers:
            owner = _get_event_callable(handler).owner
            if owner is not None and isinstance(instance, owner):
                if not any(existing is instance for existing in handler.instances):
                    handler.instances.append(instance)

    # ===== Register =====
    @staticmethod
    def register_update(func: EventCallable) -> None:
        EventManager._register_handler(EventType.OnUpdate, Handler(func))

    @staticmethod
    def register_windowresized(func: EventCallable) -> None:
        EventManager._register_handler(EventType.OnWindowResized, Handler(func))

    @staticmethod
    def register_keydown(key: key.KeyType, func: EventCallable) -> None:
        EventManager._register_handler(
            EventType.OnKeydown,
            KeyHandler(func, key.keyCode),
        )

    @staticmethod
    def register_keyup(key: key.KeyType, func: EventCallable) -> None:
        EventManager._register_handler(
            EventType.OnKeyup,
            KeyHandler(func, key.keyCode),
        )

    @staticmethod
    def register_textinput(func: EventCallable) -> None:
        EventManager._register_handler(
            EventType.OnTextInput,
            Handler(func),
        )

    @staticmethod
    def register_textediting(func: EventCallable) -> None:
        EventManager._register_handler(
            EventType.OnTextEditing,
            Handler(func),
        )

    @staticmethod
    def register_mousemove(func: EventCallable) -> None:
        EventManager._register_handler(EventType.OnMousemove, Handler(func))

    @staticmethod
    def register_mousebuttondown(
        button: mouse.MouseButtonType,
        func: EventCallable,
    ) -> None:
        EventManager._register_handler(
            EventType.OnMousebuttonDown,
            MousebuttonHandler(func, button.buttonType),
        )

    @staticmethod
    def register_mousebuttonup(
        button: mouse.MouseButtonType,
        func: EventCallable,
    ) -> None:
        EventManager._register_handler(
            EventType.OnMousebuttonUp,
            MousebuttonHandler(func, button.buttonType),
        )

    @staticmethod
    def register_mousewheelscroll(func: EventCallable) -> None:
        EventManager._register_handler(EventType.OnMousewheelScroll, Handler(func))

    # ===== Register ===== end

    @staticmethod
    def update(events: list[_pygame.event.Event]) -> None:
        EventManager.eventQueue = events

    @staticmethod
    def _handlers_for_type(event_type: EventType) -> list[HandlerBase]:
        return [
            handler
            for registered_type, handler in tuple(EventManager._handlers)
            if registered_type == event_type
        ]

    @staticmethod
    def _matches_event(handler: HandlerBase, event: _pygame.event.Event) -> bool:
        if isinstance(handler, KeyHandler):
            return handler.key == getattr(event, "key", None)
        if isinstance(handler, MousebuttonHandler):
            return handler.mousebutton == getattr(event, "button", None)
        return True

    @staticmethod
    def _handlers_for_event(event: _pygame.event.Event) -> list[HandlerBase]:
        event_type = _PYGAME_EVENT_TYPES.get(event.type)
        if event_type is None:
            return []

        return [
            handler
            for handler in EventManager._handlers_for_type(event_type)
            if EventManager._matches_event(handler, event)
        ]

    @staticmethod
    def _handler_phase(handler: HandlerBase) -> EventPhase:
        owner = _get_event_callable(handler).owner
        if owner is None:
            return EventPhase.Scene
        return getattr(owner, "_event_phase", EventPhase.Scene)

    @staticmethod
    def _invoke_handler(handler: HandlerBase, *args: _Any) -> None:
        event_func = _get_event_callable(handler)
        if event_func.owner is None:
            event_func.func(*args)
            return

        for instance in tuple(handler.instances):
            event_func.func(instance, *args)
            if args and isinstance(args[-1], Event) and args[-1].propagation_stopped:
                break

    @staticmethod
    def dispatch() -> None:
        for handler in EventManager._handlers_for_type(EventType.OnUpdate):
            EventManager._invoke_handler(handler)

        for event in tuple(EventManager.eventQueue):
            if event.type == _pygame.QUIT:
                _pygame.quit()
                _sys.exit()

            gdk_event = GDKEvent(event)
            handlers = sorted(
                EventManager._handlers_for_event(event),
                key=lambda handler: EventManager._handler_phase(handler).value,
            )
            for handler in handlers:
                EventManager._invoke_handler(handler, gdk_event)
                if gdk_event.propagation_stopped:
                    break


# ===== User Function ======
def getKey(key_data: key.KeyType) -> KeyEventData:
    keyStatus = KeyEventData(key_data, pressedKeys[key_data.keyCode], pressedKeymods)
    return keyStatus


def getMousePos() -> Vec2:
    return mouse._pos


def getMousePressed() -> mouse.MouseButtonData:
    return mouse.get_pressed()


def getMod():
    return KeyModData(_pygame.key.get_mods())


# ===== Input producing like Movements =====
class Input:
    vertical = 0
    horizontal = 0
    permission = InputPermission.Arrows | InputPermission.WASD

    @staticmethod
    def update():
        Input.vertical = 0
        Input.horizontal = 0
        if Input.permission & InputPermission.Arrows:
            if getKey(key.UP).pressed:
                Input.vertical -= 1
            if getKey(key.DOWN).pressed:
                Input.vertical += 1
            if getKey(key.LEFT).pressed:
                Input.horizontal -= 1
            if getKey(key.RIGHT).pressed:
                Input.horizontal += 1
        if Input.permission & InputPermission.WASD:
            if getKey(key.w).pressed and Input.vertical != -1:
                Input.vertical -= 1
            if getKey(key.s).pressed and Input.vertical != 1:
                Input.vertical += 1
            if getKey(key.a).pressed and Input.horizontal != -1:
                Input.horizontal -= 1
            if getKey(key.d).pressed and Input.horizontal != 1:
                Input.horizontal += 1


Event = DummyEvent | GDKEvent