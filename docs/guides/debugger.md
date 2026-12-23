# Debugger overlays

Py-GDK includes optional GUI overlays for inspecting GUI layers and scenes,
plus an FPS counter. They are ordinary GUI components attached to a `Layer`,
so they appear only while that layer is active.

## GUI debugger

`GUIDebugger` shows the GUI component tree, registered event callbacks, and
registered layers for the layer passed to its constructor.

```python
import pygdk as GDK

GDK.init(title="My Game")
layer = GDK.createLayer("main")

layer.attach(GDK.GUI.Label(u=0.0, v=0.0, text="Hello"))
gui_debugger = GDK.Debugger.GUIDebugger(layer)

GDK.run()
```

The GUI tree includes nested components and reports their position, size,
visibility, and dirty state. The callbacks tab lists registered event handlers;
the Layers tab marks the active layer.

## Scene debugger

`SceneDebugger` displays registered scenes, entities, cameras, and world
details such as tilemap dimensions and collider counts. By default, it follows
the currently active scene. Pass a scene to inspect that scene explicitly,
whether or not it is active.

```python
scene = GDK.createScene("game")
scene_debugger = GDK.Debugger.SceneDebugger(layer, scene)
```

Create the debugger after `GDK.init()` and attach it to the layer whose UI
should display the panel.

## Refreshing the panels

The panel refreshes its selected tab during the normal `GDK.run()` update loop.
Other tabs refresh when selected. To refresh every tab immediately after
changing game state, call the debugger's `update()` method:

```python
gui_debugger.update()
scene_debugger.update()
```

## FPS counter

`FpsCounter` attaches a label to the supplied layer. It displays the measured
frames per second and average frame time in milliseconds:

```python
fps_counter = GDK.Debugger.FpsCounter(layer)
```

Keep the layer active while running the game to see its debugger components.
Like other GUI components, they can be positioned or styled using the GUI
APIs.

[Back to guides](../guides.md)
