import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import pygdk as GDK


class TestToolBar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        GDK.init("GUI toolbar tests", width=320, height=160)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def click(self, button):
        callback = button.callback_clicked
        if callback is None:
            self.fail("Expected the toolbar button to have a click callback.")
        callback()

    def test_positional_text_attributes_and_button_input(self):
        toolbar = GDK.GUI.ToolBar(
            GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(2),
        )
        toolbar.push_item(GDK.ToolBarItemProperty("File", [("Open", lambda: None)]))
        button = toolbar.HC_ToolBar.items[0]

        self.assertAlmostEqual(toolbar.pos.y, 0)

        GDK.mouse._pos = button.abs_pos + GDK.Vec2(
            button.size.width / 2,
            button.size.height / 2,
        )
        GDK.mouse._pressedButton = GDK.mouse.MouseButtonData(
            True,
            False,
            False,
            False,
            False,
        )
        GDK.GUI.base.Frame._reset_g_flag()
        toolbar.update()

        self.assertTrue(button._frame.hovering)
        self.assertTrue(button._frame.clicking)

    def test_hovered_button_sets_hand_cursor_once(self):
        button = GDK.GUI.Button(0, 0, 64, 32, text="Test")
        GDK.GUI.base.Frame.g_hovering = button._frame

        with patch.object(pygame.mouse, "set_cursor") as set_cursor:
            GDK.GUI.base._update_mouse_status()

        set_cursor.assert_called_once_with(pygame.SYSTEM_CURSOR_HAND)

    def test_dropdown_draws_outside_toolbar_and_reuses_menu_buttons(self):
        called = []
        toolbar = GDK.GUI.ToolBar(
            GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(2),
            dropdownMenu_background=GDK.Background(GDK.Color(180, 20, 30)),
        )
        first_item = GDK.ToolBarItemProperty(
            "File", [("Open", lambda: called.append("open"))]
        )
        second_item = GDK.ToolBarItemProperty(
            "File", [("Save", lambda: called.append("save"))]
        )
        toolbar.push_item(first_item)
        toolbar.push_item(second_item)

        self.click(toolbar.HC_ToolBar.items[0])
        menu = toolbar.VC_DropDownMenu
        first_menu_button = menu.items[0]
        self.assertIs(first_menu_button, toolbar._dropdown_buttons[0][0])

        window = GDK.profile.window
        if window is None:
            self.fail("GDK.init did not create a window.")
        window.surface.fill((0, 0, 0))
        toolbar.draw()
        toolbar.flush()
        pixel = window.surface.get_at(
            (
                int(toolbar.abs_pos.x + menu.pos.x + 1),
                int(toolbar.abs_pos.y + menu.pos.y + 1),
            )
        )
        self.assertGreater(menu.pos.y, toolbar.size.height)
        self.assertEqual(tuple(pixel)[:3], (180, 20, 30))

        self.click(toolbar.HC_ToolBar.items[1])
        self.assertIs(menu.items[0], toolbar._dropdown_buttons[1][0])
        self.click(menu.items[0])
        self.assertEqual(called, ["save"])
        self.assertFalse(menu.visible)

        self.click(toolbar.HC_ToolBar.items[0])
        self.assertIs(menu.items[0], first_menu_button)
        self.click(toolbar.HC_ToolBar.items[0])
        self.assertFalse(menu.visible)

    def test_layer_docks_toolbar_and_resizes_its_inner_container(self):
        layer = GDK.layer.Layer()
        toolbar = GDK.GUI.ToolBar(
            GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(2),
        )
        layer.attach(toolbar)

        self.assertIn(toolbar, layer.docking_manager.get_guiObjects())
        self.assertEqual(toolbar.pos.tuple, (0, 0))

        original_size = (GDK.profile.width, GDK.profile.height)
        try:
            for width, height in ((400, 220), (500, 300)):
                GDK.profile.width = width
                GDK.profile.height = height
                toolbar.pos = GDK.Vec2(
                    GDK.profile.width / 2
                    + GDK.profile.width / 2 * toolbar.u
                    - toolbar.size.width / 2,
                    GDK.profile.height / 2
                    + GDK.profile.height / 2 * toolbar.v
                    - toolbar.size.height / 2,
                )
                GDK.mouse._pos = GDK.Vec2(0, 0)
                GDK.GUI.base.Frame._reset_g_flag()
                layer.update()

                self.assertEqual(toolbar.pos.tuple, (0, 0))
                self.assertEqual(toolbar.size.width, width)
                self.assertEqual(toolbar.HC_ToolBar.size.width, width)
        finally:
            GDK.profile.width, GDK.profile.height = original_size
            layer.update()


if __name__ == "__main__":
    unittest.main()
