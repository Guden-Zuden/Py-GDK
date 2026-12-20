# Quick start

## Install

```bash
uv add git+https://github.com/Guden-Zuden/Py-GDK.git@undone-dev2
```

## Create a window

```python
import pygdk as GDK

GDK.init(title="My Game", width=800, height=600)

layer = GDK.createLayer(layer_name="main")

label = GDK.GUI.Label(
    u=0.0,
    v=0.0,
    text="Hello, Py-GDK!",
)
layer.attach(label)

GDK.run()
```

## Add interactive GUI

```python
layer = GDK.createLayer(layer_name="main")

box = GDK.GUI.Box(
    u=0.0,
    v=0.0,
    width=120,
    height=80,
    color=(255, 70, 70),
)
layer.attach(box)


@GDK.event.OnKeydown(GDK.key.d)
def move_box(event):
    box.pos.x += 4


GDK.run()
```

## Use scenes

```python
scene = GDK.createScene(scene_name="main")

# Attach a camera, entity, or tilemap here.

GDK.changeScene(scene_name="main")
GDK.run()
```

[Back to documentation index](index.md)