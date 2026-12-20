"""Experimental."""

import ctypes as _ctypes
import time as _time

import pygame as _pg

from .. import event as _event
from .. import mouse as _mouse
from .. import profile as _profile
from ..base import *
from . import base as _base
from .containers import VContainer as _VerticalAlignContainer
from .label import Label as _Label


def _get_system_key_repeat() -> tuple[int, int]:
    system_parameters_info = _ctypes.windll.user32.SystemParametersInfoW
    system_parameters_info.argtypes = [
        _ctypes.c_uint,
        _ctypes.c_uint,
        _ctypes.c_void_p,
        _ctypes.c_uint,
    ]
    system_parameters_info.restype = _ctypes.c_int

    keyboard_delay = _ctypes.c_uint()
    keyboard_speed = _ctypes.c_uint()
    if not system_parameters_info(0x0016, 0, _ctypes.byref(keyboard_delay), 0):
        raise _ctypes.WinError()
    if not system_parameters_info(0x000A, 0, _ctypes.byref(keyboard_speed), 0):
        raise _ctypes.WinError()

    delay_ms = (keyboard_delay.value + 1) * 250
    repeats_per_second = 2.5 + (keyboard_speed.value / 31) * 27.5
    interval_ms = round(1000 / repeats_per_second)
    return delay_ms, interval_ms


class TextInput(_VerticalAlignContainer, _event.EventObject):
    _cursor_blink_interval = 0.5

    def __init__(
        self,
        u: float,
        v: float,
        width: float,
        height: float,
        text: str,
        *,
        textAttributes: TextAttributes | None = None,
        padding: Padding | None = None,
        wrap_width: int = 0,
        auto_wrap: bool = True,
        border: Border | None = None,
        animator: _base.GAnimator | None = None,
        feedback_option: FeedbackOption | None = None,
        anchor: Anchor = Anchor.CENTER,
        multiline: bool = False,
    ) -> None:
        self.multiline = multiline
        self.auto_wrap = auto_wrap
        self._text_input_started = False
        self._mouse_button_was_down = False
        self._mouse_selecting = False
        self._selection_anchor: int | None = None
        if not multiline:
            text = text.replace("\r", "").replace("\n", "")
        self._text = text
        self._cursor_index = len(text)
        self._composition_text = ""
        self._composition_start = 0
        self._composition_length = 0
        self._display_cursor_index = self._cursor_index
        self._preferred_cursor_x: int | None = None
        self._visual_lines: list[tuple[int, int, str]] = []
        self._cursor_positions: list[tuple[int, int]] = []
        self._cursor_focused = False
        self._cursor_visible = False
        self._cursor_blink_started = _time.perf_counter()

        if textAttributes is None:
            textAttributes = _profile.default_textAttributes
        self._textAttributes = textAttributes
        if padding is None:
            padding = _profile.default_padding
        if border is None:
            border = _profile.default_border
        if multiline and auto_wrap and wrap_width == 0:
            border_width = border.width if border is not None else 0
            wrap_width = max(
                1,
                int(width - padding.left - padding.right - border_width * 2),
            )
        self._wrap_width = wrap_width
        self.text_obj = _Label(
            0,
            0,
            text,
            textAttributes=textAttributes,
            padding=Padding(0),
            wrap_width=0,
        )
        self._rebuild_visual_layout()
        if self._display_text != self.text_obj._text:
            self.text_obj.set_text(self._display_text)
            self.text_obj._render_text()
        if self._display_text.endswith("\n"):
            self.text_obj.size = Vec2(
                self.text_obj.size.width,
                self.text_obj.size.height + self.text_obj.font.get_linesize(),
            )
        self._ensure_cursor_surface()
        super().__init__(
            u,
            v,
            width,
            height,
            padding=padding,
            items=[self.text_obj],
            border=border,
            animator=animator,
        )
        if feedback_option is not None:
            self.feedback_option = feedback_option
        self._anchor = anchor
        self._ensure_cursor_visible()
        # Use the text frame to hit-test the viewport while preserving scrollbar hits.
        self.text_obj._frame.element = self
        self.text_obj._frame.set_focusable()

    def update(self):
        super().update()

        focused = self._has_focus()
        now = _time.perf_counter()
        if focused != self._cursor_focused:
            self._cursor_focused = focused
            self._cursor_visible = focused
            self._cursor_blink_started = now
            self._invalidate_cursor()
        elif (
            focused and now - self._cursor_blink_started >= self._cursor_blink_interval
        ):
            self._cursor_visible = not self._cursor_visible
            self._cursor_blink_started = now
            self._invalidate_cursor()

        mouse_down = _mouse.get_pressed().left
        mouse_pos = _mouse.get_pos()
        if focused and mouse_down:
            if not self._mouse_button_was_down:
                self._mouse_selecting = self.collide_pos(mouse_pos)
                if self._mouse_selecting:
                    self._set_cursor_from_mouse(mouse_pos)
            elif self._mouse_selecting:
                self._set_cursor_from_mouse(mouse_pos, extend_selection=True)
        else:
            self._mouse_selecting = False
        self._mouse_button_was_down = mouse_down

        if focused:
            if not self._text_input_started:
                key_repeat_delay, key_repeat_interval = _get_system_key_repeat()
                _pg.key.set_repeat(key_repeat_delay, key_repeat_interval)
                _pg.key.start_text_input()
                self._text_input_started = True
        elif self._text_input_started:
            _pg.key.stop_text_input()
            self._text_input_started = False
            self._set_composition("", 0, 0)

        if focused and self._text_input_started:
            self._update_text_input_rect()

    def draw(self):
        should_redraw = self.should_draw()
        super().draw()
        if should_redraw and self.visible:
            self._draw_selection()
        if self._composition_text:
            self._draw_composition()
        if self._cursor_visible and self._has_focus():
            self._draw_cursor()

    def _draw_selection(self) -> None:
        selection = self._get_selection_range()
        if selection is None:
            return

        selection_start, selection_end = selection
        font = self.text_obj.font
        line_height = font.get_linesize()
        rendered_surface = self.text_obj._rendered_text_surface
        text_surface = self.text_obj.text_surface
        offset_x = (rendered_surface.get_width() - text_surface.get_width()) // 2
        offset_y = (rendered_surface.get_height() - text_surface.get_height()) // 2
        color = (70, 120, 220, 150)

        for row, (line_start, line_end, line) in enumerate(self._visual_lines):
            advances = self._line_advances(line)
            advances[-1] = font.size(line)[0]
            start = max(selection_start, line_start)
            end = min(selection_end, line_end)
            y = self.text_obj.pos.y + offset_y + row * line_height

            if start < end:
                x1 = advances[start - line_start]
                x2 = advances[end - line_start]
                if x1 < x2:
                    _pg.draw.rect(
                        self.surface,
                        color,
                        _pg.Rect(
                            round(self.text_obj.pos.x + offset_x + x1),
                            round(y),
                            max(1, round(x2 - x1)),
                            line_height,
                        ),
                    )

            if (
                line_end < len(self._text)
                and self._text[line_end] == "\n"
                and selection_start <= line_end < selection_end
            ):
                newline_x = self.text_obj.pos.x + offset_x + advances[-1]
                _pg.draw.rect(
                    self.surface,
                    color,
                    _pg.Rect(
                        round(newline_x),
                        round(y),
                        max(1, font.size(" ")[0]),
                        line_height,
                    ),
                )

    def _draw_composition(self) -> None:
        surface = self.text_obj.surface
        font = self.text_obj.font
        line_height = font.get_linesize()
        rendered_surface = self.text_obj._rendered_text_surface
        text_surface = self.text_obj.text_surface
        offset_y = (rendered_surface.get_height() - text_surface.get_height()) // 2
        composition_start = self._cursor_index
        composition_end = composition_start + len(self._composition_text)
        selection_start = composition_start + self._composition_start
        selection_end = min(
            selection_start + self._composition_length,
            composition_end,
        )
        color = self.text_obj._textAttributes.TextColor

        for row, (line_start, line_end, line) in enumerate(self._visual_lines):
            segment_start = max(composition_start, line_start)
            segment_end = min(composition_end, line_end)
            if segment_start >= segment_end:
                continue

            advances = self._line_advances(line)
            x1 = advances[segment_start - line_start]
            x2 = advances[segment_end - line_start]
            y = min(
                surface.get_height() - 1,
                offset_y + row * line_height + font.get_ascent() + 1,
            )
            offset_x = (rendered_surface.get_width() - text_surface.get_width()) // 2
            _pg.draw.line(
                surface,
                color,
                (offset_x + x1, y),
                (offset_x + max(x1, x2 - 1), y),
            )

            selected_start = max(selection_start, line_start)
            selected_end = min(selection_end, line_end)
            if selected_start < selected_end:
                selected_x1 = advances[selected_start - line_start]
                selected_x2 = advances[selected_end - line_start]
                selected_y = max(0, y - 2)
                _pg.draw.line(
                    surface,
                    color,
                    (offset_x + selected_x1, selected_y),
                    (offset_x + max(selected_x1, selected_x2 - 1), selected_y),
                )

    def _draw_cursor(self) -> None:
        text_surface = self.text_obj.text_surface
        rendered_surface = self.text_obj._rendered_text_surface
        font = self.text_obj.font
        line_height = font.get_linesize()
        content_offset_x = (
            rendered_surface.get_width() - text_surface.get_width()
        ) // 2
        content_offset_y = (
            rendered_surface.get_height() - text_surface.get_height()
        ) // 2
        line_index, line_x = self._cursor_positions[self._display_cursor_index]
        cursor_x = content_offset_x + line_x
        cursor_y = content_offset_y + line_index * line_height

        surface = self.text_obj.surface
        if surface.get_width() == 0 or surface.get_height() == 0:
            return
        cursor_x = min(max(0, cursor_x), surface.get_width() - 1)
        cursor_y = min(max(0, cursor_y), surface.get_height() - 1)
        cursor_color = self.text_obj._textAttributes.TextColor
        _pg.draw.line(
            surface,
            cursor_color,
            (cursor_x, cursor_y),
            (
                cursor_x,
                min(cursor_y + line_height - 1, surface.get_height() - 1),
            ),
        )

    def _invalidate_cursor(self) -> None:
        self.text_obj.set_dirty()
        self.set_dirty()

    def _update_text_input_rect(self) -> None:
        rendered_surface = self.text_obj._rendered_text_surface
        text_surface = self.text_obj.text_surface
        offset_x = (rendered_surface.get_width() - text_surface.get_width()) // 2
        offset_y = (rendered_surface.get_height() - text_surface.get_height()) // 2
        row, x = self._cursor_positions[self._display_cursor_index]
        rect = _pg.Rect(
            round(self.abs_pos.x + self.text_obj.pos.x + offset_x + x),
            round(
                self.abs_pos.y
                + self.text_obj.pos.y
                + offset_y
                + row * self.text_obj.font.get_linesize()
            ),
            1,
            self.text_obj.font.get_linesize(),
        )
        _pg.key.set_text_input_rect(rect)

    def _set_composition(self, text: str, start: int, length: int) -> None:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        if not self.multiline:
            text = text.replace("\n", "")
        start = max(0, min(start, len(text)))
        length = max(0, min(length, len(text) - start))
        if (
            text == self._composition_text
            and start == self._composition_start
            and length == self._composition_length
        ):
            return
        self._composition_text = text
        self._composition_start = start
        self._composition_length = length
        self._refresh_content_layout()

    @_event.OnTextInput()
    def on_textinput(self, e):
        if not self._has_focus():
            return

        text = e.text.replace("\r\n", "\n").replace("\r", "\n")
        if not self.multiline:
            text = text.replace("\n", "")
        if text:
            self._replace_selection_with_text(text)

    @_event.OnTextEditing()
    def on_textediting(self, e):
        if not self._has_focus():
            return
        self._set_composition(
            e.text,
            getattr(e, "start", 0),
            getattr(e, "length", 0),
        )

    @_event.OnKeydown(_event.key.BACKSPACE)
    def on_backspace(self, _e):
        if not self._has_focus() or self._composition_text:
            return
        selection = self._get_selection_range()
        if selection is not None:
            self._replace_selection_with_text("")
        elif self._cursor_index > 0:
            cursor_index = self._cursor_index - 1
            value = self._text[:cursor_index] + self._text[self._cursor_index :]
            self._set_text_and_cursor(value, cursor_index)

    @_event.OnKeydown(_event.key.DELETE)
    def on_delete(self, _e):
        if not self._has_focus() or self._composition_text:
            return
        selection = self._get_selection_range()
        if selection is not None:
            self._replace_selection_with_text("")
        elif self._cursor_index < len(self._text):
            cursor_index = self._cursor_index
            value = self._text[:cursor_index] + self._text[cursor_index + 1 :]
            self._set_text_and_cursor(value, cursor_index)

    @_event.OnKeydown(_event.key.a)
    def on_select_all(self, e):
        if (
            not self._has_focus()
            or self._composition_text
            or not self._has_command_modifier(e)
        ):
            return
        previous_anchor = self._selection_anchor
        previous_cursor = self._cursor_index
        self._selection_anchor = 0
        self._set_cursor_index(len(self._text))
        if (
            previous_anchor != self._selection_anchor
            and previous_cursor == self._cursor_index
        ):
            self._invalidate_cursor()

    @_event.OnKeydown(_event.key.c)
    def on_copy(self, e):
        if (
            not self._has_focus()
            or self._composition_text
            or not self._has_command_modifier(e)
        ):
            return
        selection = self._get_selection_range()
        if selection is None:
            return
        start, end = selection
        _pg.scrap.put_text(self._text[start:end])

    @_event.OnKeydown(_event.key.v)
    def on_paste(self, e):
        if (
            not self._has_focus()
            or self._composition_text
            or not self._has_command_modifier(e)
        ):
            return
        text = _pg.scrap.get_text()
        if text:
            self._replace_selection_with_text(text)

    @_event.OnKeydown(_event.key.RETURN)
    def on_return(self, _e):
        if not self._has_focus() or self._composition_text or not self.multiline:
            return
        self._insert_newline()

    @_event.OnKeydown(_event.key.KP_ENTER)
    def on_keypad_enter(self, _e):
        if not self._has_focus() or self._composition_text or not self.multiline:
            return
        self._insert_newline()

    @_event.OnKeydown(_event.key.LEFT)
    def on_left(self, e):
        if not self._has_focus() or self._composition_text:
            return
        selection = self._get_selection_range()
        if not self._has_shift_modifier(e) and selection is not None:
            target = selection[0]
        else:
            target = self._cursor_index - 1
        self._move_cursor(
            target,
            extend_selection=self._has_shift_modifier(e),
        )

    @_event.OnKeydown(_event.key.RIGHT)
    def on_right(self, e):
        if not self._has_focus() or self._composition_text:
            return
        selection = self._get_selection_range()
        if not self._has_shift_modifier(e) and selection is not None:
            target = selection[1]
        else:
            target = self._cursor_index + 1
        self._move_cursor(
            target,
            extend_selection=self._has_shift_modifier(e),
        )

    @_event.OnKeydown(_event.key.UP)
    def on_up(self, e):
        if self._has_focus() and not self._composition_text:
            self._move_cursor_vertically(
                -1,
                extend_selection=self._has_shift_modifier(e),
            )

    @_event.OnKeydown(_event.key.DOWN)
    def on_down(self, e):
        if self._has_focus() and not self._composition_text:
            self._move_cursor_vertically(
                1,
                extend_selection=self._has_shift_modifier(e),
            )

    def _has_focus(self) -> bool:
        return self._frame.focusing or self.text_obj._frame.focusing

    def _has_command_modifier(self, event) -> bool:
        modifiers = getattr(event, "mod", 0)
        command_modifiers = _pg.KMOD_CTRL | getattr(_pg, "KMOD_META", 0)
        return bool(modifiers & command_modifiers)

    def _has_shift_modifier(self, event) -> bool:
        return bool(getattr(event, "mod", 0) & _pg.KMOD_SHIFT)

    def _get_selection_range(self) -> tuple[int, int] | None:
        if self._selection_anchor is None:
            return None
        start = min(self._selection_anchor, self._cursor_index)
        end = max(self._selection_anchor, self._cursor_index)
        return (start, end) if start != end else None

    def _replace_selection_with_text(self, text: str) -> None:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        if not self.multiline:
            text = text.replace("\n", "")
        selection = self._get_selection_range()
        start, end = selection or (self._cursor_index, self._cursor_index)
        if not text and start == end:
            return
        value = self._text[:start] + text + self._text[end:]
        self._set_text_and_cursor(value, start + len(text))

    def collide_pos(self, pos: Vec2) -> bool:
        if not super().collide_pos(pos):
            return False

        local_x = pos.x - self.abs_pos.x
        local_y = pos.y - self.abs_pos.y
        if (
            self.v_scrollBar_obj is not None
            and local_x >= self.size.width - self.v_scrollBar_obj.bar_style.width
        ):
            return False
        if (
            self.h_scrollBar_obj is not None
            and local_y >= self.size.height - self.h_scrollBar_obj.bar_style.width
        ):
            return False
        return True

    @property
    def text(self) -> str:
        return self._text

    @text.setter
    def text(self, value: str) -> None:
        self.set_text(value)

    def set_text(self, text: str) -> None:
        if not self.multiline:
            text = text.replace("\r", "").replace("\n", "")
        self._set_text_and_cursor(text, len(text))

    def set_textAttributes(self, textAttributes: TextAttributes) -> None:
        self._textAttributes = textAttributes
        self.text_obj.set_textAttributes(textAttributes)
        self.text_obj._render_text()
        self._refresh_content_layout()

    def set_wrap_width(self, wrap_width: int) -> None:
        if self._wrap_width == wrap_width:
            return
        self._wrap_width = wrap_width
        self._refresh_content_layout()

    def set_anchor(self, anchor: Anchor) -> None:
        self.anchor = anchor

    def _calc_size(self) -> None:
        super()._calc_size()
        border_width = self._get_border_width()
        self.item_size.width += border_width * 2
        self.item_size.height += border_width * 2

    def _refresh_content_layout(self) -> None:
        self._rebuild_visual_layout()
        self.text_obj.set_text(self._display_text)
        self.text_obj._render_text()
        if self._display_text.endswith("\n"):
            self.text_obj.size = Vec2(
                self.text_obj.size.width,
                self.text_obj.size.height + self.text_obj.font.get_linesize(),
            )
        self._ensure_cursor_surface()
        self._calc_size()
        self._calc_positions()
        self._ensure_cursor_visible()
        self._cursor_visible = self._has_focus()
        self._cursor_blink_started = _time.perf_counter()
        self.set_dirty()

    def _rebuild_visual_layout(self) -> None:
        font = self.text_obj.font
        layout_text = (
            self._text[: self._cursor_index]
            + self._composition_text
            + self._text[self._cursor_index :]
        )
        lines: list[tuple[int, int, str]] = []
        text_length = len(layout_text)
        logical_start = 0

        while logical_start <= text_length:
            newline = layout_text.find("\n", logical_start)
            logical_end = newline if newline >= 0 else text_length
            logical_text = layout_text[logical_start:logical_end]
            advances = self._line_advances(logical_text)

            if not logical_text:
                lines.append((logical_start, logical_end, ""))
            else:
                row_start = 0
                while row_start < len(logical_text):
                    row_end = row_start
                    while row_end < len(logical_text):
                        width = advances[row_end + 1] - advances[row_start]
                        if self._wrap_width and width > self._wrap_width:
                            break
                        row_end += 1

                    if row_end == row_start:
                        row_end += 1
                    elif row_end < len(logical_text):
                        last_space = max(
                            (
                                index
                                for index in range(row_start, row_end)
                                if logical_text[index].isspace()
                            ),
                            default=-1,
                        )
                        if last_space > row_start:
                            row_end = last_space + 1

                    start = logical_start + row_start
                    end = logical_start + row_end
                    lines.append((start, end, layout_text[start:end]))
                    row_start = row_end

            if newline < 0:
                break
            logical_start = newline + 1

        self._visual_lines = lines
        self._display_text = "\n".join(line for _, _, line in lines)
        positions: list[tuple[int, int]] = [(0, 0)] * (text_length + 1)
        for row, (start, end, line) in enumerate(lines):
            advances = self._line_advances(line)
            advances[-1] = font.size(line)[0]
            for offset, x in enumerate(advances):
                positions[start + offset] = (row, x)
        self._cursor_positions = positions
        self._cursor_index = min(self._cursor_index, len(self._text))
        self._composition_start = min(
            self._composition_start,
            len(self._composition_text),
        )
        self._display_cursor_index = min(
            self._cursor_index + self._composition_start,
            text_length,
        )

    def _line_advances(self, text: str) -> list[int]:
        advances = [0]
        for character, metric in zip(text, self.text_obj.font.metrics(text)):
            advance = (
                metric[4]
                if metric is not None
                else self.text_obj.font.size(character)[0]
            )
            advances.append(advances[-1] + advance)
        return advances

    def _set_text_and_cursor(self, text: str, cursor_index: int) -> None:
        if not self.multiline:
            text = text.replace("\r", "").replace("\n", "")
        cursor_index = max(0, min(cursor_index, len(text)))
        composition_was_active = bool(self._composition_text)
        selection_was_active = self._selection_anchor is not None
        self._selection_anchor = None
        self._composition_text = ""
        self._composition_start = 0
        self._composition_length = 0
        if text == self._text and cursor_index == self._cursor_index:
            if composition_was_active:
                self._refresh_content_layout()
            elif selection_was_active:
                self._invalidate_cursor()
            return
        self._text = text
        self._cursor_index = cursor_index
        self._preferred_cursor_x = None
        self._refresh_content_layout()

    def _insert_newline(self) -> None:
        index = self._cursor_index
        text = self._text[:index] + "\n" + self._text[index:]
        self._set_text_and_cursor(text, index + 1)

    def _prepare_selection_move(self, extend_selection: bool) -> bool:
        previous_anchor = self._selection_anchor
        if extend_selection:
            if self._selection_anchor is None:
                self._selection_anchor = self._cursor_index
        else:
            self._selection_anchor = None
        return previous_anchor != self._selection_anchor

    def _move_cursor(
        self,
        cursor_index: int,
        *,
        extend_selection: bool = False,
    ) -> None:
        previous_cursor = self._cursor_index
        selection_changed = self._prepare_selection_move(extend_selection)
        self._preferred_cursor_x = None
        self._set_cursor_index(cursor_index)
        if selection_changed and cursor_index == previous_cursor:
            self._invalidate_cursor()

    def _set_cursor_index(self, cursor_index: int) -> None:
        if self._composition_text:
            self._composition_text = ""
            self._composition_start = 0
            self._composition_length = 0
            self._refresh_content_layout()
        cursor_index = max(0, min(cursor_index, len(self._text)))
        if cursor_index == self._cursor_index:
            return
        self._cursor_index = cursor_index
        self._display_cursor_index = cursor_index + self._composition_start
        self._reset_cursor_blink()
        self._ensure_cursor_visible()

    def _move_cursor_vertically(
        self,
        direction: int,
        *,
        extend_selection: bool = False,
    ) -> None:
        previous_cursor = self._cursor_index
        selection = self._get_selection_range()
        selection_changed = self._prepare_selection_move(extend_selection)
        if selection is not None and not extend_selection:
            self._preferred_cursor_x = None
        row, x = self._cursor_positions[self._cursor_index]
        target_row = max(0, min(row + direction, len(self._visual_lines) - 1))
        if target_row == row:
            if selection_changed:
                self._invalidate_cursor()
            return
        preferred_x = self._preferred_cursor_x
        if preferred_x is None:
            preferred_x = x
            self._preferred_cursor_x = preferred_x
        start, _, line = self._visual_lines[target_row]
        advances = self._line_advances(line)
        advances[-1] = self.text_obj.font.size(line)[0]
        offset = min(
            range(len(advances)),
            key=lambda index: abs(advances[index] - preferred_x),
        )
        target_cursor = start + offset
        self._set_cursor_index(target_cursor)
        if selection_changed and target_cursor == previous_cursor:
            self._invalidate_cursor()

    def _set_cursor_from_mouse(
        self,
        pos: Vec2,
        *,
        extend_selection: bool = False,
    ) -> None:
        if not self.collide_pos(pos):
            return
        if self._composition_text:
            self._set_composition("", 0, 0)

        text_surface = self.text_obj.text_surface
        rendered_surface = self.text_obj._rendered_text_surface
        offset_x = (rendered_surface.get_width() - text_surface.get_width()) // 2
        offset_y = (rendered_surface.get_height() - text_surface.get_height()) // 2
        text_origin_x = self.abs_pos.x + self.text_obj.pos.x + offset_x
        text_origin_y = self.abs_pos.y + self.text_obj.pos.y + offset_y
        row_height = self.text_obj.font.get_linesize()
        row = int((pos.y - text_origin_y) // row_height)
        row = max(0, min(row, len(self._visual_lines) - 1))
        start, _, line = self._visual_lines[row]
        advances = self._line_advances(line)
        advances[-1] = self.text_obj.font.size(line)[0]
        target_x = pos.x - text_origin_x
        offset = min(
            range(len(advances)),
            key=lambda index: abs(advances[index] - target_x),
        )
        cursor_index = start + offset
        cursor_changed = cursor_index != self._cursor_index
        if extend_selection:
            if self._selection_anchor is None:
                self._selection_anchor = self._cursor_index
        else:
            self._selection_anchor = cursor_index
        self._preferred_cursor_x = None
        if not cursor_changed:
            self._preferred_cursor_x = None
            self._reset_cursor_blink()
        else:
            self._set_cursor_index(cursor_index)

    def _ensure_cursor_visible(self) -> None:
        row, x = self._cursor_positions[self._display_cursor_index]
        line_height = self.text_obj.font.get_linesize()
        text_surface = self.text_obj.text_surface
        rendered_surface = self.text_obj._rendered_text_surface
        offset_x = (rendered_surface.get_width() - text_surface.get_width()) // 2
        offset_y = (rendered_surface.get_height() - text_surface.get_height()) // 2
        cursor_x = self.text_obj.pos.x + offset_x + x
        cursor_y = self.text_obj.pos.y + offset_y + row * line_height

        border_width = self._get_border_width()
        left = self._padding.left + border_width
        top = self._padding.top + border_width
        right = self.size.width - self._padding.right - border_width
        bottom = self.size.height - self._padding.bottom - border_width
        if self.v_scrollBar_obj is not None:
            right -= self.v_scrollBar_obj.bar_style.width
        if self.h_scrollBar_obj is not None:
            bottom -= self.h_scrollBar_obj.bar_style.width

        if cursor_x > right:
            self.scroll_h -= cursor_x - right
        elif cursor_x < left:
            self.scroll_h += left - cursor_x
        if cursor_y + line_height > bottom:
            self.scroll_v -= cursor_y + line_height - bottom
        elif cursor_y < top:
            self.scroll_v += top - cursor_y

        self.scroll_h = max(
            min(0, self.size.width - self.item_size.width),
            min(0, self.scroll_h),
        )
        self.scroll_v = max(
            min(0, self.size.height - self.item_size.height),
            min(0, self.scroll_v),
        )
        self._calc_positions()

    def _reset_cursor_blink(self) -> None:
        self._cursor_visible = self._has_focus()
        self._cursor_blink_started = _time.perf_counter()
        self._invalidate_cursor()

    def _ensure_cursor_surface(self) -> None:
        if self.text_obj.size.width <= 0:
            self.text_obj.size = Vec2(1, self.text_obj.size.height)
