# Profile

`GDK.profile` contains global window, font, layout, sprite, and debug settings.

```python
GDK.profile.width
GDK.profile.height
GDK.profile.window_width
GDK.profile.window_height
GDK.profile.fps
```

Set settings before `GDK.init`:

```python
GDK.profile.resizable = True
GDK.profile.surface_fill_screen = True
GDK.init(width=800, height=600)
```

Debug flags include:

- `is_show_benchmark_log`
- `is_show_gui_positions`
- `is_show_colliders`

[Back to guides](../../guides.md)
