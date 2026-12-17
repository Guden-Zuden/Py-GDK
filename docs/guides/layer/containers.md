# Containers

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `ContainerBase` | `Layer` | Items can be supplied through `items`; they are added as child elements internally. |
| `VerticalAlignContainer` | `Layer` | None beyond `ContainerBase`. |
| `HorizontalAlignContainer` | `Layer` | None beyond `ContainerBase`. |
| `GridContainer` | `Layer` | At least one of `grid_col` or `grid_row` can be used to control layout. |
| `TabContainer` | `Layer` | `TabProperty` entries describe tab names and their child elements. |

## VerticalAlignContainer

Arranges items vertically.

```python
container = GDK.GUI.VerticalAlignContainer(
    u=0.0,
    v=0.0,
    width=300,
    height=400,
    items=[label, button],
)
```

## HorizontalAlignContainer

Arranges items horizontally.

```python
container = GDK.GUI.HorizontalAlignContainer(
    u=0.0,
    v=0.0,
    width=400,
    height=100,
    items=[label, button],
)
```

## GridContainer

Arranges items in a grid.

```python
container = GDK.GUI.GridContainer(
    u=0.0,
    v=0.0,
    width=400,
    height=300,
    grid_col=3,
    grid_row=2,
    items=[box1, box2, box3],
)
```

## TabContainer

Groups elements into selectable tabs.

```python
tabs = GDK.GUI.TabContainer(
    u=0.0,
    v=0.0,
    width=400,
    height=300,
    tab_background=GDK.Background((30, 30, 30)),
    selected_tab_background=GDK.Background((70, 70, 70)),
    tab_properties=[
        GDK.TabProperty("General", [label]),
    ],
)
```

[Back to guides](../../guides.md)
