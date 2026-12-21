# Scenes

A `Scene` groups a tilemap, entities, cameras, and collision management. During
`GDK.run()`, Py-GDK updates and draws only the currently active scene.

## Create and switch scenes

Use `GDK.createScene()` to create and register a named scene. If no scene is
active yet, the first registered scene becomes active automatically; switch to
another registered scene with `GDK.changeScene()`.

```python
import pygdk as GDK

GDK.init(title="My Game")

title_scene = GDK.createScene(scene_name="title")
game_scene = GDK.createScene(scene_name="game")

GDK.changeScene(scene_name="title")
GDK.run()
```

Scene names must be non-empty and unique. Registering a duplicate name raises
`ValueError`; changing to an unknown name raises `KeyError`. Switching scenes
does not recreate or clear them: their entities and other state remain
available when you switch back.

## Add content

Attach entities and cameras to the scene. The same object is only attached
once. A camera must have a unique, non-empty name in its scene, then be selected
with `set_camera()`. See the [Entity](./entity.md) and [Camera](./camera.md)
guides for constructing them. Construct a camera after `GDK.init()`, because it
allocates a surface using the initialized window.

```python
camera = GDK.Scene.Camera(name="main", x=0, y=0)
scene.attach(player, camera)
scene.set_camera("main")
```

A scene can receive a tilemap at construction or after creation:

```python
tilemap = GDK.Scene.Tilemap()
tilemap.load("assets/level.pgmap")

scene = GDK.createScene(scene_name="game")
scene.set_tilemap(tilemap)
```

`set_tilemap()` also updates the scene's tilemap collision source. A `Collider`
is not attached directly to a scene; put colliders in a `CollisionLayer` and
register that layer with `scene.col_manager`. See the
[Collider](./collider.md) guide.

## Frame and draw order

The active scene is updated and drawn automatically by `GDK.run()`; do not call
`scene.update()` or `scene.draw()` from the game loop yourself. A scene updates
its tilemap, entities, collision manager, and active camera. It draws the
tilemap first, followed by entities in attachment order. Later-attached
entities therefore draw over earlier ones.

Without a selected camera, the scene uses the origin as the view position.

[Back to guides](../../guides.md)
