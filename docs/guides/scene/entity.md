# Entities

`Entity` combines a world position, a movement model, a sprite, and optional
animation and colliders. Attach it to a `Scene` to have the scene update and
draw it. For entities without a sprite, or for a custom drawing implementation,
use `EntityBase` as a starting point instead.

## Create and attach an entity

Initialize Py-GDK before loading a spritesheet: `Sprite.load_tile()` loads the
image through Pygame and uses the configured sprite size.

```python
import pygdk as GDK

GDK.init(title="My Game", width=800, height=600, mapSprite_size=32)

sprite = GDK.Sprite()
sprite.load_tile(
    img_filepath="assets/player.png",
    sprite_size=32,
    sprite_padding=0,
)

movement = GDK.Scene.MovementModelMob(
    accelaration=0,
    max_speed=120,
    brake=0,
)
movement.set_force(1, 0)

player = GDK.Scene.Entity(
    x=100,
    y=100,
    width=32,
    height=32,
    movement_model=movement,
    sprite=sprite,
)

scene = GDK.createScene("game")
scene.attach(player)
GDK.run()
```

Replace the example spritesheet path with an image in your project. The
`MovementModelMob.set_force(dx, dy)` method sets velocity in the given
direction, scaled by `max_speed`; movement is applied using the frame delta
time. See [Sprites](./sprite.md) and [Time](./time.md) for related APIs.

`Scene.attach()` accepts `Entity` and `EntityBase` instances. Attaching the
same entity more than once has no effect; an entity already killed is not
attached. See [Scenes](./scene.md) for scene registration and update/draw
order.

## Constructor

```python
GDK.Scene.Entity(
    x, y, width, height, movement_model, sprite,
    animator=None, collider=(),
    callback_col_enter=None,
    callback_col_stay=None,
    callback_col_leave=None,
    sprite_anchor=GDK.Anchor.CENTER,
)
```

| Argument | Meaning |
| --- | --- |
| `x`, `y` | Initial world position. |
| `width`, `height` | Dimensions used for the entity's collision rectangle. |
| `movement_model` | Required `MovementModelBase` implementation. |
| `sprite` | Required `Sprite` containing at least one surface to draw. |
| `animator` | Optional `EAnimator`; when set, its active sprite index is used. |
| `collider` | Optional sequence of colliders associated with this entity. |
| `callback_col_enter` | Optional callback for a collision entering; receives the other entity. |
| `callback_col_stay` | Optional callback for an ongoing collision; receives the other entity. |
| `callback_col_leave` | Optional callback for a collision ending; receives the other entity. |
| `sprite_anchor` | `Anchor` used to position the sprite relative to `pos`; defaults to `GDK.Anchor.CENTER`. |

`EntityBase(x, y, width, height, movement_model=None, colliders=(), ...)` is
the lower-level base class. It supplies position, movement, collision handling,
and lifecycle methods, but its `draw()` method does nothing. `Entity` requires
both `movement_model` and `sprite`.

## Position, size, and drawing

`entity.pos` is a mutable `Vec2` in world coordinates. `entity.size` stores
the width and height supplied to the constructor. The collision rectangle from
`entity.get_rect()` is centered on `pos`.

The sprite is drawn using `sprite_anchor`, which defaults to
`GDK.Anchor.CENTER`. Choose another `GDK.Anchor` value to align it differently:

```python
player = GDK.Scene.Entity(
    x=100,
    y=100,
    width=32,
    height=32,
    movement_model=movement,
    sprite=sprite,
    sprite_anchor=GDK.Anchor.BOTTOM,
)
```

You can change the anchor later by assigning another value to
`player.sprite_anchor`.

The collision rectangle is always centered on `pos`, regardless of the sprite
anchor; account for this when aligning visual and collision bounds. The
supplied width and height do not resize the sprite surface; sprite dimensions
come from the surfaces loaded into `Sprite`.

Without colliders, the entity's update applies movement directly to `pos`.
With colliders, collision resolution is responsible for moving it; register
those colliders with a `CollisionLayer` and add that layer to
`scene.col_manager`, or its position will not be advanced by the collision
manager. See [Colliders](./collider.md).

## Update hooks and lifecycle

The normal `Entity.update()` sequence is:

1. Return immediately if the entity was already killed.
2. Call `on_update()`.
3. Update the movement model.
4. Update the optional animator.
5. Call `on_late_update()`.

Override the hooks for per-frame behavior while keeping that sequence:

```python
class Enemy(GDK.Scene.Entity):
    def __init__(self, x, y, movement_model, sprite):
        super().__init__(x, y, 32, 32, movement_model, sprite)
        self.health = 100

    def on_update(self) -> None:
        if self.health <= 0:
            self.kill()
```

If `kill()` is called from `on_update()`, the base movement update is skipped,
but the animator and `on_late_update()` still run during that call. Subsequent
updates and drawing are skipped, and the scene removes the entity during its
update cycle. If overriding `update()` or `draw()`, call the corresponding
`super()` method when you want to retain the built-in behavior.

## Colliders and collision callbacks

Create colliders with `make_collision()`:

```python
player_collider = player.make_collision(GDK.ColliderType.SOLID)
```

The collider is associated with the entity but must also be attached to a
`CollisionLayer` registered with the scene:

```python
collision_layer = GDK.Scene.CollisionLayer()
collision_layer.attach(player_collider)
scene.col_manager.push("world", collision_layer)
```

Use `SOLID` to resolve movement against other solid colliders and solid
tilemap cells. Use `TRIGGER` to detect overlaps without physical resolution.
Collision callbacks are dispatched for pairs where at least one collider is a
trigger; two solid colliders resolve movement but do not generate these
callbacks. The callback receives the other entity, not a collision event
object.

Alternatively, register callbacks on an entity using its decorators:

```python
@player.OnEnter()
def on_enter(other):
    print("Started overlapping", other)


@player.OnStay()
def on_stay(other):
    pass


@player.OnExit()
def on_exit(other):
    print("Stopped overlapping", other)
```

`OnExit()` corresponds to the constructor argument `callback_col_leave`.
Callbacks run only while the collision layer is being updated and the collider
pair overlaps.

## Entity animation

Pass an `EAnimator` to `animator` to select sprite indexes over time. The
sprite must contain surfaces for each index used by the animation. See
[Animators](./animator.md) for defining and playing entity animations.

[Back to guides](../../guides.md)
