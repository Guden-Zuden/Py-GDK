# Button

`Button` creates a text button. `ImageButton` creates a button that can display
an image.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Button` | `Layer` | No separate attachment is needed for `box_obj` or `text_obj`; they are registered as child elements internally. |
| `ImageButton` | `Layer` | An `Image` instance must be passed to `image`. `ImageButton` reuses this instance and registers it as a child element internally. |

Attach the top-level button to a layer. Do not attach `Button.box_obj`,
`Button.text_obj`, or `ImageButton.image_obj` separately.

## `Button`

```python
button = GDK.GUI.Button(
    u=0.0,
    v=0.0,
    width=160,
    height=48,
    text="Start",
)
layer.attach(button)


@button.OnClicked()
def on_clicked():
    print("Started")
```

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `width` | `float` | Required | Button width in pixels. |
| `height` | `float` | Required | Button height in pixels. |
| `text` | `str` | Required | Text displayed by the button. |
| `textAttributes` | `TextAttributes` | `default_textAttributes` | Font, size, and text colors. |
| `color` | `gdk_color` | `(0, 0, 0)` | Background color. |
| `border` | `Border` | `default_border` | Border width and appearance. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `callback_clicked` | `Callable or None` | `None` | Callback invoked when the button is clicked. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |

The callback can also be supplied directly through `callback_clicked`.

```python
button = GDK.GUI.Button(
    u=0.0,
    v=0.0,
    width=160,
    height=48,
    text="Start",
    callback_clicked=on_clicked,
)
```

## `ImageButton`

```python
image_button = GDK.GUI.ImageButton(
    u=0.0,
    v=0.0,
    width=160,
    text="Play",
    image=image,
)
layer.attach(image_button)
```

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `width` | `float` | Required | Button width in pixels. |
| `text` | `str` | Required | Text displayed over the image. |
| `textAttributes` | `TextAttributes` | `default_textAttributes` | Font, size, and text colors. |
| `image` | `Image or None` | Required | Image displayed by the button. Passing `None` raises an exception. |
| `border` | `Border` | `default_border` | Border width and appearance. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `callback_clicked` | `Callable or None` | `None` | Callback invoked when the button is clicked. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |

The height of `ImageButton` is obtained from `image.size.height`.

[Back to guides](../../guides.md)
