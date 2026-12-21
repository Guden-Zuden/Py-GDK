"""Sprite-sheet loading and tile palette elements."""

from __future__ import annotations

import io
import pathlib
from typing import TYPE_CHECKING

import pygame

from .. import GUI as _GUI
from ..base import Padding

if TYPE_CHECKING:
    from .editor import TilemapEditor


def encode_tile_image(sprite: pygame.Surface) -> bytes:
    image = io.BytesIO()
    pygame.image.save(sprite, image, "PNG")
    return image.getvalue()


def decode_tile_image(image_data: bytes, tile_size: int) -> pygame.Surface:
    try:
        sprite = pygame.image.load(io.BytesIO(image_data), "tile.png")
    except pygame.error as error:
        raise ValueError(f"Invalid embedded tile image: {error}") from error
    if sprite.get_size() != (tile_size, tile_size):
        raise ValueError(f"Embedded tile image must be {tile_size}x{tile_size} pixels.")
    if pygame.display.get_init() and pygame.display.get_surface() is not None:
        return sprite.convert_alpha()
    return sprite.copy()


def load_tiles(
    tileset_path: str | pathlib.Path,
    tile_size: int,
    sprite_padding: int,
    offset_x: int,
    offset_y: int,
) -> list[pygame.Surface]:
    if tile_size <= 0:
        raise ValueError("Tile size must be positive.")
    if sprite_padding < 0 or offset_x < 0 or offset_y < 0:
        raise ValueError("Sprite padding and offsets must be non-negative.")

    image = pygame.image.load(tileset_path)
    if pygame.display.get_init() and pygame.display.get_surface() is not None:
        image = image.convert_alpha()
    else:
        image = image.copy()

    image_width, image_height = image.get_size()
    step = tile_size + sprite_padding
    sprites = [
        image.subsurface((left, top, tile_size, tile_size)).copy()
        for top in range(offset_y, image_height - tile_size + 1, step)
        for left in range(offset_x, image_width - tile_size + 1, step)
    ]
    if not sprites:
        raise ValueError(f"No {tile_size}x{tile_size} tiles found in {tileset_path}.")
    return sprites


class TilePreview(_GUI.Box):
    def __init__(
        self,
        editor: TilemapEditor,
        tile_index: int,
        sprite: pygame.Surface,
        size: int,
    ) -> None:
        super().__init__(
            0,
            0,
            size,
            size,
            color=(30, 34, 40),
            padding=Padding(0),
        )
        self.editor = editor
        self.tile_index = tile_index
        self.sprite = sprite
        self.selected = tile_index == editor.selected_tile
        self.callback_clicked = lambda: editor.select_tile(self.tile_index)

    def on_draw(self) -> None:
        self.surface.fill((30, 34, 40))
        scaled = pygame.transform.scale(self.sprite, self.size.tuple)
        self.surface.blit(scaled, (0, 0))
        if self.selected:
            pygame.draw.rect(
                self.surface,
                (255, 220, 80),
                self.surface.get_rect(),
                3,
            )

    def draw(self) -> None:
        if not self.should_draw():
            return
        _GUI.base.Element.draw(self)
        self.reset_dirty()
