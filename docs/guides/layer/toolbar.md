# ToolBar

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `ToolBar` | `Layer` | `ToolBarItemProperty` entries describe dropdown items. |

`ToolBar` creates a toolbar containing named items and dropdown menus.

```python
layer = GDK.createLayer("main")
toolbar = GDK.GUI.ToolBar()
toolbar.push_item(
    GDK.ToolBarItemProperty(
        name="File",
        pulldown_menu_items=[
            ("Open", open_file),
            ("Save", save_file),
        ],
    )
)
layer.attach(toolbar)
```

Click a toolbar item to open its dropdown. Clicking the same item again closes
it, and choosing a dropdown action runs its callback and closes the menu.
Attaching a toolbar to a layer docks it to the top and resizes it with the
layer's available width.

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `textAttributes` | `TextAttributes` | `default_textAttributes` | Text font and color settings. |
| `toolbar_background` | `Background or None` | `None` | Toolbar background. |
| `dropdownMenu_background` | `Background or None` | `None` | Dropdown menu background. |
| `bar_style` | `ScrollBarStyle` | `default_scrollbar_style` | Scrollbar style used by the toolbar. |
| `space` | `float` | `0` | Space between toolbar items. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `border` | `Border` | `Border(0, WHITE)` | Border width and appearance. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |

[Back to guides](../../guides.md)
