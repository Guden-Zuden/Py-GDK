"""
# Py-GDK

---

## Description
Py-GDK(Python Game Developer Kits) is developed for making game.

---

## Features
- profile - This includes global variables used in this package. Some options are here.
- Layer - Layer manages GUI objects and draw them.
- Scene - Scene manages tilemap, entity, and so on. (not equal scene.py)
- event - event manages event dispatching.
    - key - key objects
    - mouse - mouse objects and functions
- GUI - This includes GUI objects: Label, Button, ImageButton, and so on.
- colors - There are colors.

"""

import sys
from pathlib import Path as _Path
from typing import Optional as _Optional

import pygame

# experimental
from . import (
    GUI,
    Debugger,
    Scene,
    animator,
    colors,
    event,
    key,
    layer,
    mouse,
    profile,
    scene,
    sound,
    time,
)
from .base import *
from .GUI.base import *
from .log import *
from .sprite import Sprite
from .utils import *
from .window import (
    Window,
)


def init(
    title: str = "GameDeveloperKits",
    fps: int = 60,
    width: int = 600,
    height: int = 400,
    mapSprite_size: int = 32,
    window_width: int | None = None,
    window_height: int | None = None,
):
    from . import core

    print("This Game Developer Kits is using pygame-ce.")
    profile.title = title
    profile.fps = fps
    profile.width = width
    profile.height = height
    profile.sprite_size = mapSprite_size

    if window_width and window_height:
        profile.window_width, profile.window_height = window_width, window_height
    else:
        profile.window_width, profile.window_height = profile.width, profile.height

    core.init()


def get_availableFonts():
    import pygame as pg

    for font in pg.font.get_fonts():
        print(font)


def run():
    from . import core

    core.run()


def exit():
    from . import core

    core.exit()


def open_tilemap_editor(
    tileset_path: str | _Path | None = None,
    map_path: str | _Path = "map.pgmap",
    *,
    width: int = 20,
    height: int = 15,
    tile_size: int | None = None,
    sprite_padding: int = 0,
    offset_x: int = 0,
    offset_y: int = 0,
) -> None:
    """Open the standalone tilemap editor, optionally with an initial tile sheet."""
    from . import profile
    from .Editor import open_editor

    open_editor(
        tileset_path,
        map_path,
        width=width,
        height=height,
        tile_size=profile.sprite_size if tile_size is None else tile_size,
        sprite_padding=sprite_padding,
        offset_x=offset_x,
        offset_y=offset_y,
    )


@event.OnWindowResized()
def on_windowResized(e):
    from . import core

    profile.window_width = e.x
    profile.window_height = e.y

    new_width = 0
    new_height = 0

    if profile.surface_fill_screen:
        new_width = profile.window_width
        new_height = profile.window_height
    else:
        old_width = profile.width
        old_height = profile.height
        max_width = profile.window_width
        max_height = profile.window_height

        scaleX = max_width / old_width
        scaleY = max_height / old_height
        scale = min(scaleX, scaleY)

        new_width = old_width * scale
        new_height = old_height * scale

    if profile.surface_fill_screen:
        core.recreate_surface(new_width, new_height)

    for _layer in layer.LayerManager.layer_stack.values():
        for gui_component in _layer._GUIComponent_stack:
            gui_component.pos = Vec2(
                profile.width / 2
                + profile.width / 2 * gui_component.u
                - gui_component.size.width / 2,
                profile.height / 2
                + profile.height / 2 * gui_component.v
                - gui_component.size.height / 2,
            )
