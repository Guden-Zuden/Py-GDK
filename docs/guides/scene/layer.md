# Layers

A layer owns and draws GUI elements.

```python
menu = GDK.createLayer(layer_name="menu")
menu.attach(label, button)
GDK.changeLayer(layer_name="menu")
```

`createLayer` creates a layer and stores it in `LayerManager`.
`changeLayer` switches the active layer.

`attach` accepts supported GUI elements. Use `detach` to remove an element
from a layer.

[Back to guides](../../guides.md)
