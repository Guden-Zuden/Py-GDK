# Keyboard

`GDK.key` provides named `KeyType` constants.

```python
@GDK.event.OnKeydown(GDK.key.d)
def move_right(event):
    player.pos.x += 4
```

Common constants include:

- `A` through `Z`
- `SPACE`
- `RETURN`
- `ESCAPE`
- Arrow keys such as `UP`, `DOWN`, `LEFT`, and `RIGHT`

Use `OnKeydown` for a press and `OnKeyup` for a release.

[Back to guides](../../guides.md)
