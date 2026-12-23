# PyGDK (Game Developer Kits in Python)

PyGDK is a Python game-development toolkit built on Pygame Community Edition.
It provides GUI elements, layers, scenes, entities, tilemaps, events,
animations, audio helpers, and timing utilities.

## Installation

Run this command in a project that uses `uv`:

```bash
uv add git+https://github.com/Guden-Zuden/Py-GDK.git@undone-dev2
```

## Quick example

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

## Documentation

- [Documentation index](docs/index.md)
- [Quick start](docs/quickstart.md)
- [All guides](docs/guides.md)
- [Debugger overlays](docs/guides/debugger.md)
- [GUI Layer guides](docs/guides/layer/base.md)
- [Scene guides](docs/guides/scene/scene.md)

## Features

- GUI elements such as labels, buttons, images, containers, and text fields
- Layer and scene management
- Keyboard, mouse, and window event decorators
- Entity movement and collision handling
- Sprite, tilemap, and animator support
- Debugger overlays for GUI layers and scenes, plus an FPS counter