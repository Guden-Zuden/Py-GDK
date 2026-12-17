# Tilemap

`Tilemap` renders map sprite data and exposes a viewport for drawing.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Tilemap` | `Scene` | Optional `Sprite`; optional `MapData` can be assigned later. |
| `Sprite` | `Tilemap` or `Entity` | A loaded sprite sheet or generated surfaces. |

```python
tilemap = GDK.Scene.Tilemap(sprite=sprite)
scene = GDK.scene.Scene(tilemap=tilemap)
GDK.scene.SceneManager.push_scene(scene_name="game", scene=scene)
```

[Back to guides](../../guides.md)
