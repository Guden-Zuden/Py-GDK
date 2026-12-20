# Events

Register event handlers with decorators.

## Update

```python
@GDK.event.OnUpdate()
def update():
    print("Frame updated")
```

## Keyboard

```python
@GDK.event.OnKeydown(GDK.key.SPACE)
def jump(event):
    print("Jump")
```

## Mouse

```python
@GDK.event.OnMousebuttonDown(GDK.mouse.left)
def on_down(event):
    print("Mouse down")


@GDK.event.OnMousemove()
def on_move(event):
    print("Mouse moved")
```

## Window and wheel

```python
@GDK.event.OnWindowResized()
def resized(event):
    print(event.size)


@GDK.event.OnMousewheelScroll()
def scrolled(event):
    print("Scrolled")
```

[Back to guides](../../guides.md)
