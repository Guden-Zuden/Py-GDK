# Scrollbars

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `ScrollBarBase` | `Layer` | `item_size` and `field_size` as `Vec2` values. |
| `VerticalScrollBar` | `Layer` | No additional dependencies. |
| `HorizontalScrollBar` | `Layer` | No additional dependencies. |

Use `VerticalScrollBar` or `HorizontalScrollBar` to track a large item inside
a smaller field.

```python
vertical = GDK.GUI.VerticalScrollBar(
    u=0.0,
    v=0.0,
    item_size=GDK.Vec2(300, 900),
    field_size=GDK.Vec2(300, 400),
)
```

`ScrollBarStyle` controls width and appearance:

```python
style = GDK.ScrollBarStyle(
    width=12,
    color=(180, 180, 180),
    rounded=True,
)
```

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `item_size` | `Vec2` | Required | Size of the scrollable content. |
| `field_size` | `Vec2` | Required | Size of the visible field. |
| `bar_style` | `ScrollBarStyle` | `default_scrollbar_style` | Scrollbar size and appearance. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |

[Back to guides](../../guides.md)
