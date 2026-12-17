# Image

`Image` displays an image file inside a GUI element.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Image` | `Layer` | A readable image file. If the file is missing, Py-GDK loads `pygdk/assets/img/NoImage.png`. |

```python
image = GDK.GUI.Image(
    u=0.0,
    v=0.0,
    img_filepath="assets/player.png",
    width=128,
)
layer.attach(image)
```

The height is calculated from the source aspect ratio. `img_filepath` accepts
a string or `pathlib.Path`.

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `img_filepath` | `str or pathlib.Path` | Required | Image file to load. |
| `width` | `float` | Required | Display width in pixels. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `border` | `Border` | `Border(0, WHITE)` | Border width and appearance. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |

After changing only the width, call `resize()` to recalculate the height while
preserving the aspect ratio:

```python
image.size.width = 256
image.resize()
```

Use `resize_strict()` to resize to the exact width and height without
preserving the aspect ratio.

[Back to guides](../../guides.md)
