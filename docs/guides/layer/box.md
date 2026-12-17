# Box

`Box` is a rectangular GUI element.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Box` | `Layer` | No additional GUI elements are required. |

```python
box = GDK.GUI.Box(
    u=0.0,
    v=0.0,
    width=120,
    height=80,
    color=(255, 70, 70),
)
```

| Argument | Description |
| --- | --- |
| `u`, `v` | Normalized position. |
| `width`, `height` | Size in pixels. |
| `color` | Fill color. |
| `padding` | Inner padding. |
| `border` | Optional border. |
| `animator` | Optional GUI animator. |

```python
layer.attach(box)
```

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `width` | `float` | Required | Box width in pixels. |
| `height` | `float` | Required | Box height in pixels. |
| `color` | `gdk_color` | Required | Fill color. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `border` | `Border` | `Border(0, WHITE)` | Border width and appearance. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |

[Back to guides](../../guides.md)
