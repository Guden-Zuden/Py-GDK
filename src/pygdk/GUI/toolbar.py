from typing import Optional as _Optional

from ..base import *
from .. import profile as _profile
from .. import colors as _colors
from . import base as _base
from .. import animator as _animator


class ToolBar(_base.Element):
    def __init__(
        self,
        u: float,
        v: float,
        *,
        textAttributes: TextAttributes | None = None,
        toolbar_background: _Optional[Background] = None,
        dropdownMenu_background: _Optional[Background] = None,
        bar_style: ScrollBarStyle | None = None,
        space=0,
        padding: Padding | None = None,
        border: _base.Border | None = None,
        animator: _Optional[_animator.GAnimator] = None,
    ) -> None:
        from . import HorizontalAlignContainer, VerticalAlignContainer

        if textAttributes is None:
            textAttributes = _profile.default_textAttributes
        if bar_style is None:
            bar_style = _profile.default_scrollbar_style
        if padding is None:
            padding = _profile.default_padding
        if border is None:
            border = _profile.default_border
        super().__init__(
            u,
            v,
            _profile.width,
            textAttributes.FontSize + padding.top + padding.bottom,
            padding=padding,
            border=border,
            animator=animator,
        )
        self.pos.y += self.size.height / 2
        self.textAttributes = textAttributes
        self.HC_ToolBar = HorizontalAlignContainer(
            0,
            0,
            _profile.width,
            textAttributes.FontSize + padding.top + padding.bottom,
            background=toolbar_background,
            padding=padding,
            bar_style=bar_style,
            lock_vertical_scroll=True,
            lock_horizontal_scroll=False,
            space=space,
            border=border,
        )
        self.set_child(self.HC_ToolBar)
        self.HC_ToolBar.pos = Vec2(0, 0)
        self.VC_DropDownMenu = VerticalAlignContainer(
            0,
            0,
            50,
            100,
            background=dropdownMenu_background,
            padding=padding,
            lock_vertical_scroll=True,
            lock_horizontal_scroll=True,
            space=space,
            border=border,
        )
        self.VC_DropDownMenu.visible = False
        self.set_child(self.VC_DropDownMenu)

        self.toolbar_properties: list[ToolBarItemProperty] = []

    def push_item(self, toolbar_item_property: ToolBarItemProperty) -> None:
        from . import Button

        button = Button(
            0,
            0,
            100,
            self.size.height,
            text=toolbar_item_property.name,
            textAttributes=self.textAttributes,
            color=Color(0, 0, 0, 0),
        )

        def on_click():
            property = next(
                (
                    property
                    for property in self.toolbar_properties
                    if property.name == button._text
                ),
                None,
            )
            if property:
                self.on_clicked_toolbar_item(property)

        button.callback_clicked = on_click
        button.size = Vec2(button.text_obj.size.width, self.textAttributes.FontSize)
        self.HC_ToolBar.push_item(button)
        self.toolbar_properties.append(toolbar_item_property)

    def on_clicked_toolbar_item(self, property: ToolBarItemProperty):
        from . import Button
        from .. import event

        for item in self.VC_DropDownMenu.items:
            item.visible = False  # TODO: ISSUE: ボタンオブジェクトがイベントハンドラに残りメモリリーク的なことが起きている。

        self.VC_DropDownMenu.items.clear()
        for property_item in property.pulldown_menu_items:
            button = Button(
                0,
                0,
                50,
                self.textAttributes.FontSize,
                text=property_item[0],
                textAttributes=self.textAttributes,
                color=(0, 0, 0, 0),
                callback_clicked=property_item[1],
            )
            button.size.width = button.text_obj.size.width
            self.VC_DropDownMenu.push_item(button)

        for item in self.VC_DropDownMenu.items:
            item.visible = True

        index = self.toolbar_properties.index(property)
        self.VC_DropDownMenu.pos = Vec2(*self.HC_ToolBar.items[index].pos)
        self.VC_DropDownMenu.pos.y += self.HC_ToolBar.items[index].size.height
        self.VC_DropDownMenu.size = Vec2(
            self.VC_DropDownMenu.item_size.width, self.VC_DropDownMenu.item_size.height
        )
        self.VC_DropDownMenu.visible = True

    def update(self) -> None:
        if not self.should_update():
            return
        self.HC_ToolBar.update()
        self.VC_DropDownMenu.update()
        super().update()

    def draw(self) -> None:
        if not self.should_draw():
            return
        super().draw()
        self.HC_ToolBar.draw()
        self.VC_DropDownMenu.draw()
        self.reset_dirty()
