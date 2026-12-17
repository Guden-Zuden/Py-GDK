# Scenes

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Scene` | `SceneManager` through `createScene` | A name. An optional `Tilemap` can be supplied. |
| `Entity` | `Scene` | Movement model and sprite. |
| `Camera` | `Scene` | Camera name and position. |
| `Collider` | An entity or `CollisionLayer` | Parent entity and `ColliderType`. |

[Back to guides](../../guides.md)

A scene owns entities, tilemaps, cameras, and collision management.

```python
game = GDK.createScene(scene_name="game")
game.attach(player)

GDK.changeScene(scene_name="game")
```

Use `attach` to add entities:

```python
game.attach(entity)
```

Use `register_camera` or scene camera methods to control a scene camera.
