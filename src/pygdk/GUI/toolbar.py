import pygame as _pg

from .. import animator as _animator
from .. import profile as _profile
from ..base import *
from . import base as _base


class ToolBar(_base.Element):
    def __init__(
        self,
        textAttributes: TextAttributes | None = None,
        *,
        toolbar_background: Background | None = None,
        dropdownMenu_background: Background | None = None,
        bar_style: ScrollBarStyle | None = None,
        space: float = 0,
        padding: Padding | None = None,
        border: _base.Border | None = None,
        animator: _animator.GAnimator | None = None,
    ) -> None:
        from . import HContainer, VContainer

        if textAttributes is None:
            textAttributes = _profile.default_textAttributes
        if bar_style is None:
            bar_style = _profile.default_scrollbar_style
        if padding is None:
            padding = _profile.default_padding
        if border is None:
            border = _profile.default_border
        super().__init__(
            0,
            0,
            _profile.width,
            textAttributes.FontSize + padding.top + padding.bottom,
            padding=padding,
            border=border,
            animator=animator,
        )
        self.pos = Vec2(0, 0)
        self.textAttributes = textAttributes
        self.HC_ToolBar = HContainer(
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
        self.VC_DropDownMenu = VContainer(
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
        self._dropdown_buttons: list[list[_base.Element]] = []
        self._open_item_index: int | None = None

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

        def on_click() -> None:
            self.on_clicked_toolbar_item(toolbar_item_property)

        button.callback_clicked = on_click
        button.size = Vec2(button.text_obj.size.width, self.size.height)
        self.HC_ToolBar.push_item(button)
        self.toolbar_properties.append(toolbar_item_property)

        menu_buttons: list[_base.Element] = []
        for label, callback in toolbar_item_property.pulldown_menu_items:

            def on_menu_item_clicked(callback=callback) -> None:
                self._close_dropdown_menu()
                callback()

            menu_button = Button(
                0,
                0,
                50,
                self.size.height,
                text=label,
                textAttributes=self.textAttributes,
                color=(0, 0, 0, 0),
                callback_clicked=on_menu_item_clicked,
            )
            menu_button.size.width = menu_button.text_obj.size.width
            menu_buttons.append(menu_button)
        self._dropdown_buttons.append(menu_buttons)
        self.set_dirty()

    def _close_dropdown_menu(self) -> None:
        for item in self.VC_DropDownMenu.items:
            item.visible = False
        self.VC_DropDownMenu.visible = False
        self._open_item_index = None
        self.set_dirty()

    def on_clicked_toolbar_item(self, property: ToolBarItemProperty) -> None:
        index = self.toolbar_properties.index(property)
        if self._open_item_index == index:
            self._close_dropdown_menu()
            return

        buttons = self._dropdown_buttons[index]
        if not buttons:
            self._close_dropdown_menu()
            return

        for item in self.VC_DropDownMenu.items:
            item.visible = False
        self.VC_DropDownMenu.set_items(buttons)
        for item in buttons:
            item.visible = True

        self.VC_DropDownMenu.size = Vec2(
            self.VC_DropDownMenu.item_size.width,
            self.VC_DropDownMenu.item_size.height,
        )
        self.VC_DropDownMenu.pos = Vec2(
            self.HC_ToolBar.items[index].pos.x,
            self.HC_ToolBar.items[index].pos.y
            + self.HC_ToolBar.items[index].size.height,
        )
        self.VC_DropDownMenu.visible = True
        self._open_item_index = index
        self.set_dirty()

    def flush(self, surface: _pg.Surface | None = None) -> None:
        super().flush(surface)
        if not self.should_flush() or not self.VC_DropDownMenu.visible:
            return

        if surface is None:
            assert _profile.window
            target_surface = _profile.window.surface
            parent_pos = self.abs_pos
        else:
            target_surface = surface
            parent_pos = Vec2(0, 0)
        self.VC_DropDownMenu._flush_into(target_surface, parent_pos)

    def update(self) -> None:
        if not self.should_update():
            return
        if self.HC_ToolBar.size.width != self.size.width:
            self.HC_ToolBar.size = Vec2(
                self.size.width,
                self.HC_ToolBar.size.height,
            )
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
