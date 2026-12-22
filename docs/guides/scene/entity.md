# Entity

`Entity` combines position, movement, sprite rendering, animation, and
colliders.

## Extend `Entity`

`Entity` can be subclassed to add game-specific state and behavior. Call
`super().__init__()` so the entity's position, movement model, sprite, and
optional animator are initialized. `Scene.attach()` accepts `Entity` subclasses.

```python
class Enemy(GDK.Scene.Entity):
    def __init__(self, x, y, movement_model, sprite):
        super().__init__(x, y, 32, 32, movement_model, sprite)
        self.health = 100

    def on_update(self) -> None:
        if self.health <= 0:
            self.kill()


enemy = Enemy(100, 100, movement, sprite)
scene.attach(enemy)
```

`on_update()` is called for a living entity before its movement model and
animator are updated. Override it for per-frame behavior without replacing the
entity's normal update sequence. Entities already killed before an update are
skipped.
`on_late_update()` is called for a living entity after its movement model and
animator are updated. As mentioned above, the rest remains the same.

If you override `update()` instead, call `super().update()` to keep the normal
movement and animation updates. If you override `draw()`, call
`super().draw(view_position)` to retain the entity's sprite and collider debug
drawing.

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

## Add a collider

Use `make_collision()` after constructing the entity to create a collider
attached to that entity:

```python
enemy.make_collision(GDK.Scene.ColliderType.SOLID)
```

[Back to guides](../../guides.md)
