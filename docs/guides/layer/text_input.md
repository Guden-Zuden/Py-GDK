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

When focused, the field displays pygame-ce IME pre-edit text inline with an
underline. The active conversion range is additionally marked when pygame-ce
reports it. The text is added to the field only after the IME commits it. Pygame
GDK enables SDL's native IME UI by default so the operating system can show its
candidate list; an explicit `SDL_IME_SHOW_UI` environment value is preserved.

Select text by dragging with the mouse or using Shift+Arrow keys. Ctrl+A selects
all text, Ctrl+C copies the selection, and Ctrl+V replaces the selection with
clipboard text. Backspace and Delete remove selected text. Command shortcuts are
supported on platforms that use Meta.

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `text` | `str` | Required | Initial text. |
| `textAttributes` | `TextAttributes` | `default_textAttributes` | Font, size, and text colors. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `wrap_width` | `int` | `0` | Explicit wrap width. Positive values are honored; `0` uses the available field width when `auto_wrap` is enabled. |
| `auto_wrap` | `bool` | `True` | For multiline input with `wrap_width=0`, enables wrapping at the available field width. Set to `False` to let lines extend horizontally. |
| `border` | `Border` | `Border(0, WHITE)` | Border width and appearance. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |
| `feedback_option` | `FeedbackOption or None` | `None` | Enables hover and click feedback. |
| `anchor` | `Anchor` | `Anchor.CENTER` | Element anchor. |

[Back to guides](../../guides.md)
