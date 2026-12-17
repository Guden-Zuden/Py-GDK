# TextInput

`TextInput` is a text field derived from `Label`.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `TextInput` | `Layer` | No additional GUI elements are required. |

```python
field = GDK.GUI.TextInput(
    u=0.0,
    v=0.0,
    text="",
)
```

Use text attributes, padding, borders, feedback options, and anchor settings
to customize the field.

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `text` | `str` | Required | Initial text. |
| `textAttributes` | `TextAttributes` | `default_textAttributes` | Font, size, and text colors. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `wrap_width` | `int` | `0` | Wrap length. |
| `border` | `Border` | `Border(0, WHITE)` | Border width and appearance. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |
| `feedback_option` | `FeedbackOption or None` | `None` | Enables hover and click feedback. |
| `anchor` | `Anchor` | `Anchor.CENTER` | Element anchor. |

[Back to guides](../../guides.md)
