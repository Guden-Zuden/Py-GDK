# Slider

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `SliderBase` | `Layer` | No additional GUI elements are required. |
| `HSlider` | `Layer` | No additional GUI elements are required. |
| `VSlider` | `Layer` | No additional GUI elements are required. |

Use `HSlider` or `VSlider` to track a large item inside a smaller field.

```python
slider = GDK.GUI.HSlider(
    u=0, 
    v=0, 
    track_width=5, 
    track_length=300, 
    handle_radius=10, 
    min_value=0, 
    max_value=100, 
    step_value=5, 
    value=50, 
    border=GDK.Border(1, GDK.colors.WHITE)
)

@slider.OnValueChanged()
def on_value_changed(new_value: float):
    print(new_value)
```

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `track_width` | `float` | Required | Track width. |
| `track_length` | `float` | Required | Track length. |
| `handle_radius` | `float` | Required | Handle radius. |
| `min_value` | `float` | Required | Minimum value. |
| `max_value` | `float` | Required | Maximum value. |
| `step_value` | `float` | Required | Step value. |
| `value` | `float` | Required | Value. |
| `padding` | `Padding or None` | `None` | Inner Padding. |
| `border` | `Border or None` | `None` | Border width and appearance. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |
| `feedback_option` | `FeedbackOption or None` | `None` | Enables hover and click feedback. |
| `anchor` | `Anchor` | `Anchor.CENTER` | Element anchor. |

[Back to guides](../../guides.md)
