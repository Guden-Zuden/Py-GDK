# Scene entities

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `EntityBase` | `Scene` through `Scene.attach` | Position, size, and optionally a movement model or colliders. |
| `Entity` | `Scene` | A movement model and `Sprite`; optional animator and colliders. |
| `Camera` | `Scene` | A name and position. |

`EntityBase` is the base class for entities and cameras. It stores position,
size, velocity, movement behavior, colliders, and collision callbacks.

```python
entity = GDK.Scene.Entity(
    x=0,
    y=0,
    width=32,
    height=32,
    movement_model=movement_model,
    sprite=sprite,
)
```

`make_collision` adds a collider:

```python
collider = entity.make_collision(GDK.Scene.ColliderType.SOLID)
```

Use `OnEnter`, `OnStay`, and `OnExit` on `EntityBase` to register callbacks.

[Back to guides](../../guides.md)
