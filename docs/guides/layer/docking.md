# Docking

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `DockingManager` | GUI owner, usually a `Layer` | A `width` and `height` area plus `Element` objects to dock. |
| `DockingData` | Internal to `DockingManager` | A GUI element and `DockingDirection`. |

`DockingManager` places GUI elements along the top, bottom, left, or right
of an area.

```python
manager = GDK.GUI.DockingManager(width=800, height=600)
manager.dock(
    gui_component=panel,
    docking_direction=GDK.DockingDirection.LEFT,
)
```

Available directions are `TOP`, `BOTTOM`, `LEFT`, and `RIGHT`.
Docking is currently experimental.

[Back to guides](../../guides.md)
