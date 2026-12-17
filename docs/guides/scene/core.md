# Core

## Initialize

```python
GDK.init(
    title="My Game",
    fps=60,
    width=800,
    height=600,
)
```

`GDK.init` initializes Pygame, the window, clock, and global profile settings.

## Run and exit

```python
GDK.run()
GDK.exit()
```

`GDK.run` starts the main loop. `GDK.exit` shuts down Pygame and exits the
process.

For debugging fonts, use `GDK.get_availableFonts()`.

[Back to guides](../../guides.md)
