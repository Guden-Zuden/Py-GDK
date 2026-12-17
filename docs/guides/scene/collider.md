# Colliders

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Collider` | Entity | An `EntityBase` and `ColliderType`. |
| `TilemapCollider` | Tilemap | A tilemap instance. |
| `CollisionLayer` | `CollisionManager` | A name and one or more colliders. |
| `CollisionManager` | `Scene` | The scene collision manager is created internally. |

```python
collider = entity.make_collision(type=GDK.ColliderType.SOLID)

collision_layer = GDK.Scene.CollisionLayer()
collision_layer.attach(collider)
scene.col_manager.push("world", collision_layer)
```

`SOLID` colliders participate in collision resolution.
`TRIGGER` colliders detect overlaps without physical resolution.

[Back to guides](../../guides.md)
