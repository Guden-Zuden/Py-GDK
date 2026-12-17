# Mouse

Get the current mouse position or button state:

```python
position = GDK.mouse.get_pos()
pressed = GDK.mouse.get_pressed()

if pressed.left:
    print(position)
```

`MouseButtonData` contains `left`, `middle`, `right`, `x1`, and `x2`.

Use `GDK.mouse.left`, `GDK.mouse.middle`, and `GDK.mouse.right` with mouse
event decorators.

[Back to guides](../../guides.md)
