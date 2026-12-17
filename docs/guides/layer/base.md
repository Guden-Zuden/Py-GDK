# GUI base helpers

The `pygdk.GUI.base` module provides internal helpers for converting GUI
coordinates and updating the mouse cursor.

## Coordinate systems

- `pos`: pixel position in the upper-left coordinate system.
- `uv`: normalized position. `(-1, -1)` is the upper-left corner and
  `(1, 1)` is the lower-right corner.
- `width` and `height`: the element's dimensions in pixels.

When an element has a parent, `pos` and `uv` are converted relative to that
parent. For a root element, they use the window dimensions.

## `_pos2uv`

```python
def _pos2uv(pos: Vec2, width: float, height: float) -> Vec2:
```

Converts a window-relative pixel position to a normalized `uv` position.

```python
uv = _pos2uv(Vec2(400, 300), 200, 100)
```

## `_pos2uv_elm`

```python
def _pos2uv_elm(
    pos: Vec2,
    width: float,
    height: float,
    parent_width: float,
    parent_height: float,
) -> Vec2:
```

Converts a pixel position relative to an element's parent to `uv`.

This helper differs from `_pos2uv` because it uses `parent_width` and
`parent_height` instead of the window size.

```python
uv = _pos2uv_elm(Vec2(50, 25), 100, 50, 400, 300)
```

## `_uv2pos`

```python
def _uv2pos(
    uv: tuple[float, float],
    width: float,
    height: float,
    anchor: Anchor | None = None,
) -> Vec2:
```

Converts a window-relative `uv` position to a pixel position. When `anchor`
is specified, the position is adjusted so the element is aligned to that
anchor.

```python
pos = _uv2pos((0.0, 0.0), 200, 100)
```

The example above places the center of a 200 x 100 element at the window
center.

## `_uv2pos_elm`

```python
def _uv2pos_elm(
    uv: tuple[float, float],
    width: float,
    height: float,
    parent_width: float,
    parent_height: float,
    anchor: Anchor | None = None,
) -> Vec2:
```

Converts an element-relative `uv` position to a pixel position relative to
its parent.

```python
pos = _uv2pos_elm((0.0, 0.0), 100, 50, 400, 300)
```

The example above places the center of a 100 x 50 element at the center of
its 400 x 300 parent.

## `_update_mouse_status`

```python
def _update_mouse_status() -> None:
```

Updates the Pygame system cursor based on the element currently under the
pointer.

- Use the hand cursor for `Button`, `ImageButton`, and `LinkLabel` elements.
- Use the arrow cursor for all other elements.

This helper is intended for internal use and reads `Frame.g_hovering`.

[Back to guides](../../guides.md)