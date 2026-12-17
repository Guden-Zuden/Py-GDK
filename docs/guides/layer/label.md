# Label

`Label` displays text. `LinkLabel` provides separate text styles for normal
and hovered states.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Label` | `Layer` | No additional GUI elements are required. |
| `LinkLabel` | `Layer` | No additional GUI elements are required. |

```python
label = GDK.GUI.Label(u=0.0, v=0.0, text="Hello")
```

```python
attributes = GDK.TextAttributes(
    Font="arial",
    FontSize=24,
    TextColor=(255, 255, 255),
)

label = GDK.GUI.Label(
    u=0.0,
    v=0.0,
    text="Hello",
    textAttributes=attributes,
)
```

Set `wrap_width` to wrap text automatically.

```python
link = GDK.GUI.LinkLabel(
    u=0.0,
    v=0.0,
    text="Documentation",
)
```

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `text` | `str` | Required | Text to display. |
| `textAttributes` | `TextAttributes` | `default_textAttributes` | Font, size, and text colors. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `wrap_width` | `int` | `0` | Wrap length. `0` disables wrapping. |
| `border` | `Border` | `Border(0, WHITE)` | Border width and appearance. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |
| `feedback_option` | `FeedbackOption or None` | `None` | Enables hover and click feedback. |
| `anchor` | `Anchor` | `Anchor.CENTER` | Element anchor. |

`LinkLabel` additionally accepts `hovered_textAttributes`. When the pointer is
hovering and this value is set, it replaces the normal text attributes.

[Back to guides](../../guides.md)
