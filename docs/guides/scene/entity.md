# Entity

`Entity` combines position, movement, sprite rendering, animation, and
colliders.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `Entity` | `Scene` | A `MovementModelBase` and `Sprite`. |
| `Collider` | Entity or `CollisionLayer` | An entity and `ColliderType`. |

```python
entity = GDK.Scene.Entity(
    x=100,
    y=100,
    width=32,
    height=32,
    movement_model=movement,
    sprite=sprite,
)
scene.attach(entity)
```

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `x`, `y` | `float` | Required | World position. |
| `width`, `height` | `float` | Required | Entity size. |
| `movement_model` | `MovementModelBase` | Required | Movement behavior. |
| `sprite` | `Sprite` | Required | Rendering data. |
| `animator` | `EAnimator or None` | `None` | Optional entity animator. |
| `collider` | `Sequence[Collider]` | `()` | Initial colliders. |
| `callback_col_enter` | `Callable or None` | `None` | Called on collision enter. |
| `callback_col_stay` | `Callable or None` | `None` | Called during collision. |
| `callback_col_leave` | `Callable or None` | `None` | Called on collision exit. |

[Back to guides](../../guides.md)
