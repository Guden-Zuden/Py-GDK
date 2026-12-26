"""
Contains Values to be used globally.
"""

import pygame as _pg

from .base import (
    Border,
    Padding,
    ScrollBarStyle,
    TextAttributes,
    Color,
    colors,
)
from .window import Window

window: Window | None = None
clock: _pg.time.Clock | None = None

title: str = "GameDeveloperKits"
fps: int = 60
width: int = 400
height: int = 300
window_width: int = 400
window_height: int = 300

default_fontsize: int = 20
default_font: _pg.font.Font | None = None
default_padding = Padding(4)
default_textAttributes = TextAttributes("msgothic", 20, (255, 255, 255))
default_border = Border(0, colors.WHITE)
default_scrollbar_style = ScrollBarStyle()
default_slider_track_color = Color(80, 80, 255)
default_slider_handle_color = Color(255, 255, 255)

sprite_size: int = 32

# surface_size_locked = False
# """If true, surface size cannot be changed."""
surface_fill_screen = False
"""If false, surface size will be changed depending on the aspect ratio."""
# surface_scale: int = 2
# """surface_scale must be set before calling init()"""

resizable = False
"""resizable must be set before calling init()"""

# === private flag ===
_gdk_executed = False

# === For debug ===
is_show_benchmark_log: bool = False
is_show_gui_positions: bool = False
is_show_colliders: bool = False

import pathlib

_directory = pathlib.Path(__file__).parent

import ctypes as _ctypes

SPI_GETSCROLLLINES = 0x0068
lines = _ctypes.c_uint()
_success = _ctypes.windll.user32.SystemParametersInfoW(
    SPI_GETSCROLLLINES, 0, _ctypes.byref(lines), 0
)
lines_per_scroll = lines.value * 32 if _success else 3 * 32


__all__ = [
    # "screen",
    # "surface",
    "window",
    "clock",
    "title",
    "fps",
    "width",
    "height",
    "window_width",
    "window_height",
    "default_fontsize",
    "default_font",
    "default_padding",
    "default_textAttributes",
    "default_border",
    "default_scrollbar_style",
    "sprite_size",
    "surface_fill_screen",
    "resizable",
    "is_show_benchmark_log",
    "is_show_gui_positions",
    "is_show_colliders",
    "lines_per_scroll",
]
