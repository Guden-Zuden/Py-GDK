from collections.abc import Callable as _Callable
from dataclasses import dataclass as _dataclass
from typing import Self as _Self

import pytweening as _pytweening

from . import GUI as _GUI
from . import time as _time


@_dataclass
class AnimFrame:
    sprite_index: int
    time: float


@_dataclass
class AnimEnd:
    time: float


class EAnimData:
    def __init__(self, frame_datas: list[AnimFrame | AnimEnd]) -> None:
        # check whether frame data is empty.
        if len(frame_datas) == 0:
            raise Exception("frame data is empty.")
        # check sorted time
        if frame_datas != sorted(frame_datas, key=lambda frame_data: frame_data.time):
            raise Exception("time of frame data is not sorted.")
        # check AnimEnd
        if type(frame_datas[-1]) is not AnimEnd:
            raise Exception("AnimEnd must be set the end of frame_datas.")

        self.frame_datas: list[AnimFrame | AnimEnd] = frame_datas

        self._timer = _time.Timer()
        self.current_index = 0

    def reset(self) -> None:
        self._timer.reset()
        self.current_index = 0

    def update(self, loop: bool = True) -> bool:
        self._timer.update()
        while (
            self.current_index < len(self.frame_datas) - 1
            and self.frame_datas[self.current_index + 1].time <= self._timer.time
        ):
            self.current_index += 1

        end_index = len(self.frame_datas) - 1
        if (
            self.current_index == end_index
            and self._timer.time > self.frame_datas[end_index].time
        ):
            if loop:
                self.reset()
            else:
                return True
        return False


class EAnimator:
    """Entity Animator"""

    def __init__(self, anim_datas: dict[str, EAnimData]) -> None:
        self.current_anim: EAnimData | None = None
        self.anim_datas: dict[str, EAnimData] = anim_datas
        self._loop = True
        self._on_complete: _Callable[[], None] | None = None
        self._completed = False

    def play(
        self,
        animation_name: str,
        loop: bool = True,
        on_complete: _Callable[[], None] | None = None,
    ) -> None:
        animation = self.anim_datas[animation_name]
        animation.reset()
        self.current_anim = animation
        self._loop = loop
        self._on_complete = on_complete
        self._completed = False

    def update(self):
        if self.current_anim is None or self._completed:
            return
        if self.current_anim.update(loop=self._loop):
            self._completed = True
            if self._on_complete is not None:
                self._on_complete()

    def get_index(self) -> int:
        if self.current_anim is None:
            raise Exception("Any animation are not played.")

        current_frame = self.current_anim.frame_datas[self.current_anim.current_index]
        if isinstance(current_frame, AnimEnd):
            current_frame = next(
                (
                    frame
                    for frame in reversed(
                        self.current_anim.frame_datas[: self.current_anim.current_index]
                    )
                    if isinstance(frame, AnimFrame)
                ),
                None,
            )
        if not isinstance(current_frame, AnimFrame):
            raise Exception("Current animation has no sprite frame.")
        return current_frame.sprite_index

    def is_playing(self, target_anim_name: str) -> bool:
        return (
            self.current_anim is not None
            and not self._completed
            and self.anim_datas.get(target_anim_name) is self.current_anim
        )


class EasingBase:
    def __init__(self, dx: float, dy: float, dt: float) -> None:
        self.dx, self.dy = dx, dy
        self.dt = dt

    def update(self, timer: _time.Timer) -> tuple[float, float]: ...


class EasingLinear(EasingBase):
    def update(self, timer: _time.Timer) -> tuple[float, float]:
        buf = _pytweening.linear(timer.time / self.dt)
        dx = self.dx * buf
        dy = self.dy * buf
        return (dx, dy)


class EasingInCubic(EasingBase):
    def update(self, timer: _time.Timer) -> tuple[float, float]:
        buf = _pytweening.easeInCubic(timer.time / self.dt)
        dx = self.dx * buf
        dy = self.dy * buf
        return (dx, dy)


class GAnimBase:
    """GUI Animation"""

    def __init__(self) -> None:
        self.start_x = 0.0
        self.start_y = 0.0
        self.dx = 0.0
        self.dy = 0.0
        self.is_ended = False
        self.timer = _time.Timer()

    def begin(self, gui_component: _GUI.base.Element) -> None:
        self.timer.reset()
        self.start_x = gui_component.pos.x
        self.start_y = gui_component.pos.y
        self.is_ended = False

    def end(self) -> None:
        self.is_ended = True

    def reset(self) -> None:
        self.is_ended = False
        self.timer.reset()

    def update(self, gui_component: _GUI.base.Element) -> None: ...


class GAnim_MoveTo(GAnimBase):
    """Move the object"""

    def __init__(
        self, dx: float, dy: float, dt: float, easing: EasingBase | None = None
    ) -> None:
        super().__init__()
        self.dx = dx
        self.dy = dy
        self.dt = dt
        if easing is None:
            self.easing = EasingLinear(dx, dy, dt)
        else:
            self.easing = easing

    def update(self, gui_component: _GUI.base.Element):
        self.timer.update()

        x, y = self.easing.update(self.timer)

        gui_component.pos.x = self.start_x + x
        gui_component.pos.y = self.start_y + y

        if self.dt < self.timer.time:
            self.end()
            gui_component.pos.x = self.start_x + self.dx
            gui_component.pos.y = self.start_y + self.dy


class GAnim_Play(GAnimBase):
    def __init__(self, GUI_Animator: GAnimator, anim_name: str) -> None:
        super().__init__()
        self.GUI_Animator = GUI_Animator
        self.anim_name = anim_name

    def update(self, gui_component: _GUI.base.Element):
        self.timer.update()

        # if self.is_ended == False:
        if self.GUI_Animator.playing_anim_data is None:
            self.GUI_Animator.play(self.anim_name)

        if (
            self.GUI_Animator.playing_anim_data is None
            or self.GUI_Animator.playing_anim_data.current_anim is None
        ):
            return
        if self.GUI_Animator.playing_anim_data.current_anim.is_ended:
            self.end()


class GAnimData:
    def __init__(self) -> None:
        self.current_anim: GAnimBase | None = None
        self.anim_datas: list[GAnimBase] = []
        self.anim_index = 0

        self.anim_end = False

    def begin(self, gui_component: _GUI.base.Element):
        self.anim_end = False
        self.anim_index = 0
        if self.current_anim is None:
            return

        self.current_anim.begin(gui_component)
        self.current_anim = None

    def update(self, gui_component: _GUI.base.Element):
        if self.current_anim is None:
            if self.anim_datas == []:
                raise Exception("[GAnimData]: Animation data is empty.")

            self.current_anim = self.anim_datas[self.anim_index]

        if self.current_anim.is_ended:
            if self.anim_index >= len(self.anim_datas) - 1:
                # print(f"anim_end: {self.anim_index}")
                self.anim_index = 0
                self.anim_end = True
                self.current_anim.reset()
            else:
                self.anim_index += 1
            self.current_anim = self.anim_datas[self.anim_index]
            self.current_anim.reset()
            self.current_anim.start_x = gui_component.pos.x
            self.current_anim.start_y = gui_component.pos.y

        self.current_anim.update(gui_component)

    def moveTo(
        self,
        delta_x: float,
        delta_y: float,
        time: float,
        easing: EasingBase | None = None,
    ) -> _Self:
        self.anim_datas.append(GAnim_MoveTo(delta_x, delta_y, time, easing))
        if self.current_anim is None:
            self.current_anim = self.anim_datas[0]
        return self

    def play(self, GUI_Animator: GAnimator, anim_name: str):
        self.anim_datas.append(GAnim_Play(GUI_Animator, anim_name))
        return self


class GAnimator:
    def __init__(self, gui_component: _GUI.base.Element) -> None:
        self.gui_component: _GUI.base.Element = gui_component
        self.anim_datas: dict[str, GAnimData] = {}
        self.playing_anim_data: GAnimData | None = None

    def add_anim(self, anim_name: str, anim_data: GAnimData):
        self.anim_datas[anim_name] = anim_data
        # print(f"[GAnimator.add_anim]: added {anim_name}")

    def play(self, anim_name: str):
        """play animation"""
        self.playing_anim_data = self.anim_datas[anim_name]
        self.playing_anim_data.begin(self.gui_component)
        # print(f"[GAnimator.play]: play {anim_name}")

    def playd(self, anim_name: str):
        """play animation if any animation is not played"""
        if self.playing_anim_data:
            return
        self.playing_anim_data = self.anim_datas[anim_name]
        self.playing_anim_data.begin(self.gui_component)
        # print(f"[GAnimator.playf]: play {anim_name}")

    def update(self):
        if self.playing_anim_data is None:
            return

        if self.playing_anim_data.anim_end:
            self.playing_anim_data = None
            return

        self.playing_anim_data.update(self.gui_component)


__all__ = [
    "AnimFrame",
    "EAnimData",
    "EAnimator",
    "EasingLinear",
    "GAnimData",
    "GAnim_MoveTo",
    "GAnimator",
]
