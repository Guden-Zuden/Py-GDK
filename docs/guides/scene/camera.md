# Camera

`Camera` follows a world position or entity.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Camera` | `Scene` | A unique camera name and position. |

```python
camera = GDK.Scene.Camera(
    name="main",
    x=0,
    y=0,
    smoothing=0.1,
)
scene.attach(camera)
scene.set_camera("main")

camera.following_entity = player
```

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `name` | `str` | Required | Camera name used by `Scene.set_camera`. |
| `x`, `y` | `float` | Required | Initial camera position. |
| `smoothing` | `float` | `1.0` | Camera follow response. |

[Back to guides](../../guides.md)
