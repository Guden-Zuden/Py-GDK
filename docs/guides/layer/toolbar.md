# ToolBar

## Attach dependencies

| Object | Attach target | Required dependencies |
| --- | --- | --- |
| `ToolBar` | `Layer` | `ToolBarItemProperty` entries describe dropdown items. |

`ToolBar` creates a toolbar containing named items and dropdown menus.

```python
toolbar = GDK.GUI.ToolBar(u=0.0, v=0.0)
```

Toolbar items are described with `ToolBarItemProperty`:

```python
item = GDK.ToolBarItemProperty(
    name="File",
    pulldown_menu_items=[
        ("Open", open_file),
        ("Save", save_file),
    ],
)
```

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `u` | `float` | Required | Horizontal normalized position. |
| `v` | `float` | Required | Vertical normalized position. |
| `textAttributes` | `TextAttributes` | `default_textAttributes` | Text font and color settings. |
| `toolbar_background` | `Background or None` | `None` | Toolbar background. |
| `dropdownMenu_background` | `Background or None` | `None` | Dropdown menu background. |
| `bar_style` | `ScrollBarStyle` | `default_scrollbar_style` | Scrollbar style used by the toolbar. |
| `space` | `float` | `0` | Space between toolbar items. |
| `padding` | `Padding` | `default_padding` | Inner padding. |
| `border` | `Border` | `Border(0, WHITE)` | Border width and appearance. |
| `animator` | `GAnimator or None` | `None` | Optional GUI animator. |

[Back to guides](../../guides.md)
