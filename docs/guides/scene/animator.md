# Animators

Py-GDK provides two animation systems:

| System | Main classes | Purpose |
| --- | --- | --- |
| Entity animator | `AnimFrame`, `AnimEnd`, `EAnimData`, `EAnimator` | Selects sprite indexes in response to elapsed time. |
| GUI animator | `GAnimData`, `GAnimator`, `GAnim_MoveTo` | Changes GUI element properties over time. |

Both systems use `Timer` for elapsed-time updates. An animator must belong to
the element or entity that calls `update()`.

## Entity animations

### `AnimFrame`

```python
AnimFrame(sprite_index: int, time: float)
```

Defines a sprite frame and the elapsed time at which it becomes active.

- `sprite_index`: Index passed to `Sprite.draw()`.
- `time`: Activation time in seconds.

### `AnimEnd`

```python
AnimEnd(time: float)
```

Marks the end time of an entity animation.

`EAnimData` requires `AnimEnd` to be the final item in `frame_datas`. It also
requires all entries to be ordered by time. `EAnimator.play()` uses this time
to determine when an animation completes or loops.

### `EAnimData`

```python
idle = GDK.animator.EAnimData(
    [
        GDK.animator.AnimFrame(sprite_index=0, time=0.0),
        GDK.animator.AnimFrame(sprite_index=1, time=0.10),
        GDK.animator.AnimFrame(sprite_index=2, time=0.20),
        GDK.animator.AnimEnd(time=0.40),
    ]
)
```

`EAnimData.update()` advances the internal timer and updates
`current_index`. The current index can be read through `EAnimator.get_index()`.

### `EAnimator`

```python
entity_animator = GDK.animator.EAnimator(
    {
        "idle": idle,
        "walk": walk,
    }
)
entity_animator.play("idle")
```

`EAnimator` stores named `EAnimData` instances in `anim_datas`.

| Method | Description |
| --- | --- |
| `play(animation_name, loop=True, on_complete=None)` | Starts the named animation from its first frame. |
| `update()` | Updates the currently selected animation. |
| `get_index()` | Returns the active sprite index. Raises an exception if no animation is playing. |
| `is_playing(target_anim_name)` | Returns whether the named animation is currently running. |

`loop` defaults to `True`, preserving the repeating behavior. Set it to
`False` to play once. An optional zero-argument `on_complete` callback runs
once after a non-looping animation passes its `AnimEnd.time`. If the animation
loops, it does not complete and the callback is not called.

```python
entity_animator.play("walk")  # Repeats until another animation is played.
entity_animator.play(
    "attack",
    loop=False,
    on_complete=lambda: entity_animator.play("idle"),
)
```

Calling `play()` again restarts the selected animation from its first frame.
After a non-looping animation completes, its last sprite frame remains
available for drawing, while `is_playing("attack")` returns `False`.

Attach an entity animator to an entity:

```python
entity = GDK.Scene.Entity(
    x=100,
    y=100,
    width=32,
    height=32,
    movement_model=movement,
    sprite=sprite,
    animator=entity_animator,
)
scene.attach(entity)
```

`Entity.update()` calls `EAnimator.update()`. `Entity.draw()` calls
`get_index()` and passes that index to `Sprite.draw()`. `sprite` should therefore
contain surfaces at the indexes used by `AnimFrame`.

Switch animations from game code:

```python
entity_animator.play("walk")
```

Unknown names raise a `KeyError` through the `anim_datas` dictionary lookup.
Calling `get_index()` before `play()` raises an exception. Completion callbacks
run from the entity's normal update cycle; the callback should accept no
arguments.

## GUI animations

### `GAnimData`

`GAnimData` describes an ordered sequence of GUI animation actions.
`moveTo()` adds a `GAnim_MoveTo` action and returns `GAnimData`, allowing
method chaining.

```python
sequence = (
    GDK.animator.GAnimData()
    .moveTo(delta_x=100, delta_y=0, time=0.5)
    .moveTo(delta_x=-100, delta_y=40, time=0.5)
)
```

Each `GAnim_MoveTo` stores a delta relative to the position where that action
begins.

| Argument | Type | Description |
| --- | --- | --- |
| `delta_x` | `float` | Horizontal movement added to the starting position. |
| `delta_y` | `float` | Vertical movement added to the starting position. |
| `time` | `float` | Duration in seconds. |
| `easing` | `EasingBase or None` | Optional easing implementation. |

### `GAnimator`

```python
button = GDK.GUI.Button(
    u=0.0,
    v=0.0,
    width=160,
    height=48,
    text="Start",
)

animator = GDK.animator.GAnimator(gui_component=button)
animator.add_anim(anim_name="entry", anim_data=sequence)
animator.play(anim_name="entry")
button.animator = animator
```

The `GAnimator` may also be passed to the element constructor when the
animator has already been created. `GAnimator` only needs the target element
and is created after that element is available.

| Method | Description |
| --- | --- |
| `add_anim(name, anim_data)` | Registers an animation sequence. |
| `play(name)` | Starts or restarts a named animation sequence. |
| `playd(name)` | Starts the animation only if no animation is currently active. |
| `update()` | Advances the currently playing sequence. |

For a GUI element, assign the `GAnimator` through `button.animator`, or pass
it as the `animator` argument if the animator was constructed separately.

`Element.update()` calls `GAnimator.update()` every frame. Therefore:

- The GUI element must be attached to an active layer.
- The same `GAnimator` owns the element position during playback.
- `GAnimator.play()` replaces `playing_anim_data` with the named sequence.
- `GAnimator.playd()` prevents a currently active sequence from being replaced.

Unknown names raise a `KeyError`. An empty `GAnimData` raises an exception only
when it is updated.

## Easing

The following easing implementations are available:

| Class | Behavior |
| --- | --- |
| `EasingLinear` | Constant-speed movement. |
| `EasingInCubic` | Starts slowly and accelerates. |

Pass an easing instance to `moveTo()`:

```python
ease = GDK.animator.EasingInCubic(dx=100, dy=20, dt=0.5)

sequence = GDK.animator.GAnimData().moveTo(
    delta_x=100,
    delta_y=20,
    time=0.5,
    easing=ease,
)
```

When no easing is provided, `GAnim_MoveTo` uses `EasingLinear`.
`GAnim_MoveTo` calculates progress with the animation timer and explicitly
sets the final position when elapsed time exceeds the requested duration.

## Nested GUI sequences

`GAnimData.play()` queues another `GAnimator` sequence:

```python
sequence_a = GDK.animator.GAnimData().moveTo(
    delta_x=50,
    delta_y=0,
    time=0.25,
)

animator_a = GDK.animator.GAnimator(gui_component=panel)
animator_a.add_anim(anim_name="a", anim_data=sequence_a)

sequence_b = GDK.animator.GAnimData()
sequence_b.play(GUI_Animator=animator_a, anim_name="a")

animator_b = GDK.animator.GAnimator(gui_component=panel)
animator_b.add_anim(anim_name="b", anim_data=sequence_b)
animator_b.play(anim_name="b")
```

This nested action starts the target animator while the outer GUI sequence is
running. The nested action remains active until the target sequence completes.

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `EAnimator` | `Entity` | At least one named `EAnimData`; a `Sprite` containing the referenced sprite indexes. |
| `GAnimator` | GUI `Element` | A target GUI element and at least one named `GAnimData`. |
| `GAnimData` | `GAnimator` | One or more animation actions. |

The target object must remain in an active layer or scene so its `update()`
method is called by the application loop.

[Back to guides](../../guides.md)
