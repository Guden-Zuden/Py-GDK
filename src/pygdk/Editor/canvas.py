"""Map viewport rendering, painting, and keyboard navigation."""

from __future__ import annotations

import math
from collections.abc import Iterator
from typing import TYPE_CHECKING

import pygame

from .. import GUI as _GUI
from .. import event as _event
from .. import mouse as _mouse
from .. import time as _time
from ..base import Border, Padding, Vec2

if TYPE_CHECKING:
    from .editor import TilemapEditor


def rasterize_line(
    start: tuple[int, int], end: tuple[int, int]
) -> Iterator[tuple[int, int]]:
    x, y = start
    end_x, end_y = end
    delta_x = abs(end_x - x)
    step_x = 1 if x < end_x else -1
    delta_y = -abs(end_y - y)
    step_y = 1 if y < end_y else -1
    error = delta_x + delta_y

    while True:
        yield x, y
        if (x, y) == (end_x, end_y):
            return
        doubled_error = 2 * error
        if doubled_error >= delta_y:
            error += delta_y
            x += step_x
        if doubled_error <= delta_x:
            error += delta_x
            y += step_y


class MapCanvas(_GUI.Box):
    _pan_speed = 600.0
    _max_frame_delta = 0.05
    _wheel_tiles = 3
    _min_zoom = 0.25
    _max_zoom = 4.0

    def __init__(
        self,
        editor: TilemapEditor,
        width: int,
        height: int,
    ) -> None:
        super().__init__(
            0,
            0,
            width,
            height,
            color=(24, 27, 31),
            padding=Padding(0),
            border=Border(1, (100, 110, 125)),
        )
        self.editor = editor
        self.callback_clicked = self._on_left_click
        self.callback_mousewheelscrolled = self._on_mousewheel
        self._stroke_button: int | None = None
        self._last_stroke_cell: tuple[int, int] | None = None
        self._fill_applied = False
        self._tool_mode: bool | None = None
        self._scaled_sprite_size = 0
        self._scaled_sprite_ids: tuple[int, ...] = ()
        self._scaled_sprites: list[pygame.Surface] = []

    def _on_left_click(self) -> None:
        self._apply_pointer_action(1)
        self._reset_stroke()

    def _scroll_limits(self) -> tuple[float, float]:
        tile_size = self._screen_tile_size()
        return (
            max(0.0, self.editor.map_data.width * tile_size - self.size.width),
            max(0.0, self.editor.map_data.height * tile_size - self.size.height),
        )

    def _screen_tile_size(self) -> float:
        return self.editor.tile_size * self.editor.zoom

    def _clamp_scroll(self) -> None:
        max_x, max_y = self._scroll_limits()
        self.editor.scroll_x = min(max(0.0, self.editor.scroll_x), max_x)
        self.editor.scroll_y = min(max(0.0, self.editor.scroll_y), max_y)

    def _cell_at_mouse(self) -> tuple[int, int] | None:
        position = _event.getMousePos() - self.abs_pos
        tile_size = self._screen_tile_size()
        cell = (
            math.floor((self.editor.scroll_x + position.x) / tile_size),
            math.floor((self.editor.scroll_y + position.y) / tile_size),
        )
        if (
            0 <= cell[0] < self.editor.map_data.width
            and 0 <= cell[1] < self.editor.map_data.height
        ):
            return cell
        return None

    def _reset_stroke(self) -> None:
        self._stroke_button = None
        self._last_stroke_cell = None
        self._fill_applied = False
        self._tool_mode = None

    def _apply_pointer_action(self, button: int) -> None:
        cell = self._cell_at_mouse()
        if cell is None:
            self._reset_stroke()
            return
        if self._stroke_button != button or self._tool_mode != self.editor.fill_mode:
            self._stroke_button = button
            self._last_stroke_cell = None
            self._fill_applied = False
            self._tool_mode = self.editor.fill_mode

        if self.editor.fill_mode:
            if not self._fill_applied:
                self.editor.fill_at(*cell, button)
                self._fill_applied = True
            return

        if self._last_stroke_cell is None:
            cells = (cell,)
        else:
            cells = rasterize_line(self._last_stroke_cell, cell)
        for x, y in cells:
            self.editor.paint_at(x, y, button)
        self._last_stroke_cell = cell

    def _on_mousewheel(self, event) -> None:
        if pygame.key.get_mods() & pygame.KMOD_CTRL:
            if event.y:
                self.zoom_at(1.1**event.y, _event.getMousePos() - self.abs_pos)
            return
        distance = self._screen_tile_size() * self._wheel_tiles
        self.editor.scroll_x -= event.x * distance
        self.editor.scroll_y -= event.y * distance
        self._clamp_scroll()
        self.set_dirty()

    def zoom_at(self, factor: float, point: Vec2 | None = None) -> None:
        if point is None:
            point = Vec2(self.size.width / 2, self.size.height / 2)
        old_tile_size = self._screen_tile_size()
        zoom = min(self._max_zoom, max(self._min_zoom, self.editor.zoom * factor))
        if zoom == self.editor.zoom:
            return
        map_x = (self.editor.scroll_x + point.x) / old_tile_size
        map_y = (self.editor.scroll_y + point.y) / old_tile_size
        self.editor.zoom = zoom
        new_tile_size = self._screen_tile_size()
        self.editor.scroll_x = map_x * new_tile_size - point.x
        self.editor.scroll_y = map_y * new_tile_size - point.y
        self._clamp_scroll()
        self.set_dirty()

    def set_zoom(self, zoom: float) -> None:
        zoom = min(self._max_zoom, max(self._min_zoom, zoom))
        self.zoom_at(zoom / self.editor.zoom)

    def _pan_with_keyboard(self) -> None:
        keys = pygame.key.get_pressed()
        direction_x = int(keys[pygame.K_d]) - int(keys[pygame.K_a])
        direction_y = int(keys[pygame.K_s]) - int(keys[pygame.K_w])
        if direction_x == 0 and direction_y == 0:
            return

        delta_time = min(max(_time.dt, 0.0), self._max_frame_delta)
        if delta_time == 0:
            return

        magnitude = math.hypot(direction_x, direction_y)
        distance = self._pan_speed * delta_time / magnitude
        old_scroll = (self.editor.scroll_x, self.editor.scroll_y)
        self.editor.scroll_x += direction_x * distance
        self.editor.scroll_y += direction_y * distance
        self._clamp_scroll()
        if old_scroll != (self.editor.scroll_x, self.editor.scroll_y):
            self.set_dirty()

    def on_update(self) -> None:
        self._pan_with_keyboard()
        if not self._frame.hovering:
            self._reset_stroke()
            return
        pressed = _mouse.get_pressed()
        if pressed.left:
            self._apply_pointer_action(1)
        elif pressed.right:
            self._apply_pointer_action(3)
        else:
            self._reset_stroke()

    def on_draw(self) -> None:
        self.surface.fill((24, 27, 31))
        tile_size = self._screen_tile_size()
        pixel_tile_size = max(1, round(tile_size))
        scaled_sprites = (
            self._get_scaled_sprites(pixel_tile_size) if self.editor.sprites else []
        )
        scroll_x = self.editor.scroll_x
        scroll_y = self.editor.scroll_y
        start_x = max(0, math.floor(scroll_x / tile_size))
        start_y = max(0, math.floor(scroll_y / tile_size))
        end_x = min(
            self.editor.map_data.width,
            math.ceil((scroll_x + self.size.width) / tile_size) + 1,
        )
        end_y = min(
            self.editor.map_data.height,
            math.ceil((scroll_y + self.size.height) / tile_size) + 1,
        )

        for layer in self.editor.map_data.map_datas:
            for y in range(start_y, end_y):
                for x in range(start_x, end_x):
                    tile = layer.data[y][x]
                    rect = pygame.Rect(
                        round(x * tile_size - scroll_x),
                        round(y * tile_size - scroll_y),
                        pixel_tile_size,
                        pixel_tile_size,
                    )
                    if layer.name == "collision":
                        if tile > 0:
                            pygame.draw.rect(self.surface, (205, 70, 70), rect, 3)
                    elif tile >= 0:
                        if scaled_sprites:
                            sprite = scaled_sprites[tile % len(scaled_sprites)]
                            self.surface.blit(sprite, rect)
                        else:
                            pygame.draw.rect(self.surface, (105, 50, 80), rect)
                            pygame.draw.line(
                                self.surface,
                                (220, 110, 150),
                                rect.topleft,
                                rect.bottomright,
                                2,
                            )

        first_column = math.floor(scroll_x / tile_size)
        last_column = math.ceil((scroll_x + self.size.width) / tile_size)
        for column in range(first_column, last_column + 1):
            position = round(column * tile_size - scroll_x)
            pygame.draw.line(
                self.surface,
                (67, 72, 80),
                (position, 0),
                (position, int(self.size.height)),
            )

        first_row = math.floor(scroll_y / tile_size)
        last_row = math.ceil((scroll_y + self.size.height) / tile_size)
        for row in range(first_row, last_row + 1):
            position = round(row * tile_size - scroll_y)
            pygame.draw.line(
                self.surface,
                (67, 72, 80),
                (0, position),
                (int(self.size.width), position),
            )

    def _get_scaled_sprites(self, pixel_size: int) -> list[pygame.Surface]:
        sprite_ids = tuple(id(sprite) for sprite in self.editor.sprites)
        if (
            self._scaled_sprite_size != pixel_size
            or self._scaled_sprite_ids != sprite_ids
        ):
            self._scaled_sprites = [
                pygame.transform.scale(sprite, (pixel_size, pixel_size))
                for sprite in self.editor.sprites
            ]
            self._scaled_sprite_size = pixel_size
            self._scaled_sprite_ids = sprite_ids
        return self._scaled_sprites

    def draw(self) -> None:
        if not self.should_draw():
            return
        _GUI.base.Element.draw(self)
        self.reset_dirty()
