# Sprites

`Sprite` loads and stores Pygame surfaces for tilemaps or entities.

```python
sprite = GDK.Sprite()
sprite.load_tile(
    img_filepath="assets/tiles.png",
    sprite_size=32,
    sprite_padding=0,
)
```

`load_tile` reads a spritesheet and slices surfaces using `sprite_size`.
`sprite_padding` reserves space between sprites.

[Back to guides](../../guides.md)
