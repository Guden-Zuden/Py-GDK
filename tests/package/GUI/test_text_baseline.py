import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import pygdk as GDK


class TestTextBaseline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        GDK.init("GUI text baseline tests", width=320, height=160)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_rounded_horizontal_scrollbar_keeps_a_horizontal_thumb(self):
        bar = GDK.GUI.HorizontalScrollBar(
            0,
            0,
            GDK.Vec2(600, 18),
            GDK.Vec2(280, 18),
            bar_style=GDK.ScrollBarStyle(
                width=10,
                color=(0, 255, 255),
                rounded=True,
            ),
            padding=GDK.Padding(0),
        )
        bar.draw()

        left_rows = [
            y for y in range(bar.surface.get_height()) if bar.surface.get_at((10, y)).a
        ]
        right_rows = [
            y for y in range(bar.surface.get_height()) if bar.surface.get_at((120, y)).a
        ]
        self.assertEqual(left_rows, right_rows)

    def test_label_baseline_is_independent_of_glyph_bounds(self):
        text_style = GDK.TextAttributes("consolas", 18, GDK.colors.WHITE)
        labels = [
            GDK.GUI.Label(0, 0, text, text_style, padding=GDK.Padding(0))
            for text in ("H", "gyp")
        ]

        for label in labels:
            label.draw()
            self.assertAlmostEqual(
                label._get_baseline_offset(),
                label.font.get_ascent(),
            )

        self.assertAlmostEqual(
            labels[0]._get_baseline_offset(),
            labels[1]._get_baseline_offset(),
        )

    def test_horizontal_container_aligns_button_text_baselines(self):
        padding = GDK.Padding(0)
        buttons = [
            GDK.GUI.Button(
                0,
                0,
                80,
                40,
                text="gyp",
                textAttributes=GDK.TextAttributes(font, 18, GDK.colors.WHITE),
                padding=padding,
            )
            for font in ("consolas", "msgothic")
        ]
        container = GDK.GUI.HContainer(
            0,
            0,
            220,
            60,
            items=buttons,
            padding=padding,
        )

        self.assertIs(buttons[0].parent, container)
        baselines = [button.pos.y + button._get_baseline_offset() for button in buttons]
        self.assertAlmostEqual(baselines[0], baselines[1])

    def test_label_reuses_text_rendering_for_non_text_changes(self):
        label = GDK.GUI.Label(
            0,
            0,
            "cached",
            GDK.TextAttributes(
                "consolas",
                18,
                GDK.colors.WHITE,
                OutlineWidth=1,
                OutlineColor=GDK.colors.BLACK,
            ),
            padding=GDK.Padding(0),
        )
        label.draw()

        render_count = 0
        create_cache = label._create_text_cache

        def count_cache_creations(textAttributes):
            nonlocal render_count
            render_count += 1
            return create_cache(textAttributes)

        label._create_text_cache = count_cache_creations
        label.set_dirty()
        label.draw()
        self.assertEqual(render_count, 0)

        label.set_text("updated")
        label.draw()
        self.assertEqual(render_count, 1)

        label._textAttributes.TextColor = (255, 0, 0)
        label.draw()
        self.assertEqual(render_count, 2)

    def test_label_update_does_not_dirty_unchanged_root_position(self):
        label = GDK.GUI.Label(
            0,
            0,
            "stable",
            GDK.TextAttributes("consolas", 18, GDK.colors.WHITE),
            padding=GDK.Padding(0),
        )
        label.draw()

        GDK.mouse._pos = GDK.Vec2(10000, 10000)
        GDK.GUI.base.Frame._reset_g_flag()
        label.update()

        self.assertFalse(label.should_draw())

    def test_label_uses_current_profile_defaults(self):
        original_text_attributes = GDK.profile.default_textAttributes
        original_padding = GDK.profile.default_padding
        original_border = GDK.profile.default_border
        try:
            GDK.profile.default_textAttributes = GDK.TextAttributes(
                "consolas",
                23,
                GDK.colors.WHITE,
            )
            GDK.profile.default_padding = GDK.Padding(7)
            GDK.profile.default_border = GDK.Border(2, GDK.colors.RED)

            label = GDK.GUI.Label(0, 0, "default")
            link_label = GDK.GUI.LinkLabel(0, 0, "default link")

            self.assertIs(
                label._textAttributes,
                GDK.profile.default_textAttributes,
            )
            self.assertIs(
                link_label._textAttributes,
                GDK.profile.default_textAttributes,
            )
            self.assertIs(label._padding, GDK.profile.default_padding)
            self.assertIs(label._border, GDK.profile.default_border)
            self.assertEqual(label._textAttributes.FontSize, 23)
        finally:
            GDK.profile.default_textAttributes = original_text_attributes
            GDK.profile.default_padding = original_padding
            GDK.profile.default_border = original_border

    def test_gui_elements_use_current_profile_defaults(self):
        original_text_attributes = GDK.profile.default_textAttributes
        original_padding = GDK.profile.default_padding
        original_border = GDK.profile.default_border
        original_scrollbar_style = GDK.profile.default_scrollbar_style
        try:
            GDK.profile.default_textAttributes = GDK.TextAttributes(
                "consolas",
                21,
                GDK.colors.WHITE,
            )
            GDK.profile.default_padding = GDK.Padding(6)
            GDK.profile.default_border = GDK.Border(3, GDK.colors.RED)
            GDK.profile.default_scrollbar_style = GDK.ScrollBarStyle(
                width=14,
                color=GDK.colors.BLUE,
                rounded=True,
            )

            box = GDK.GUI.Box(0, 0, 40, 20, color=GDK.colors.GREEN)
            button = GDK.GUI.Button(0, 0, 80, 30, text="Button")
            text_input = GDK.GUI.TextInput(0, 0, 100, 40, "text")
            vertical = GDK.GUI.VContainer(0, 0, 100, 100)
            scrollbar = GDK.GUI.VerticalScrollBar(
                0,
                0,
                GDK.Vec2(100, 300),
                GDK.Vec2(100, 100),
            )

            self.assertIs(box._padding, GDK.profile.default_padding)
            self.assertIs(box._border, GDK.profile.default_border)
            self.assertIs(button._padding, GDK.profile.default_padding)
            self.assertIs(button._border, GDK.profile.default_border)
            self.assertIs(
                button._textAttributes,
                GDK.profile.default_textAttributes,
            )
            self.assertIs(text_input._padding, GDK.profile.default_padding)
            self.assertIs(text_input._border, GDK.profile.default_border)
            self.assertIs(vertical._padding, GDK.profile.default_padding)
            self.assertIs(vertical._border, GDK.profile.default_border)
            self.assertIs(vertical.bar_style, GDK.profile.default_scrollbar_style)
            self.assertIs(
                scrollbar.padding
                if hasattr(scrollbar, "padding")
                else scrollbar._padding,
                GDK.profile.default_padding,
            )
            self.assertIs(scrollbar.bar_style, GDK.profile.default_scrollbar_style)
        finally:
            GDK.profile.default_textAttributes = original_text_attributes
            GDK.profile.default_padding = original_padding
            GDK.profile.default_border = original_border
            GDK.profile.default_scrollbar_style = original_scrollbar_style

    def test_text_input_scrolls_content_within_its_configured_size(self):
        GDK.mouse._pos = GDK.Vec2(10000, 10000)
        GDK.GUI.base.Frame._reset_g_flag()
        text_style = GDK.TextAttributes("consolas", 14, GDK.colors.WHITE)
        multiline = GDK.GUI.TextInput(
            0,
            0,
            80,
            40,
            "",
            textAttributes=text_style,
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
            multiline=True,
        )
        multiline.set_text("\n".join(["line"] * 8))
        multiline.update()

        self.assertEqual(multiline.size.tuple, (80, 40))
        self.assertGreater(multiline.item_size.height, multiline.size.height)
        self.assertIsNotNone(multiline.v_scrollBar_obj)
        self.assertLess(multiline.scroll_v, 0)
        multiline.scroll_v = 0
        multiline._calc_positions()
        multiline.on_mousewheelscroll(type("WheelEvent", (), {"y": -1})())
        self.assertLess(multiline.scroll_v, 0)

        single_line = GDK.GUI.TextInput(
            0,
            0,
            40,
            30,
            "",
            textAttributes=text_style,
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
        )
        single_line.set_text("a" * 20)
        single_line.update()

        self.assertEqual(single_line.size.tuple, (40, 30))
        self.assertGreater(single_line.item_size.width, single_line.size.width)
        self.assertIsNotNone(single_line.h_scrollBar_obj)
        self.assertLess(single_line.scroll_h, 0)

    def test_text_input_can_disable_automatic_wrapping(self):
        text_style = GDK.TextAttributes("consolas", 14, GDK.colors.WHITE)
        wrapped = GDK.GUI.TextInput(
            0,
            0,
            40,
            70,
            "abcdefgh",
            textAttributes=text_style,
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
            multiline=True,
        )
        unwrapped = GDK.GUI.TextInput(
            0,
            0,
            40,
            70,
            "abcdefgh",
            textAttributes=text_style,
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
            multiline=True,
            auto_wrap=False,
        )
        fixed_width = GDK.GUI.TextInput(
            0,
            0,
            40,
            70,
            "abcdefgh",
            textAttributes=text_style,
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
            multiline=True,
            auto_wrap=False,
            wrap_width=20,
        )

        self.assertGreater(len(wrapped._visual_lines), 1)
        self.assertEqual(unwrapped._wrap_width, 0)
        self.assertEqual(len(unwrapped._visual_lines), 1)
        self.assertGreater(unwrapped.item_size.width, unwrapped.size.width)
        self.assertGreater(len(fixed_width._visual_lines), 1)

    def test_text_input_scrolls_newline_caret_to_the_viewport_bottom(self):
        field = GDK.GUI.TextInput(
            0,
            0,
            300,
            400,
            "_",
            textAttributes=GDK.TextAttributes("msgothic", 10, GDK.colors.WHITE),
            padding=GDK.Padding(4),
            border=GDK.Border(1, GDK.colors.WHITE),
            multiline=True,
        )
        field.text_obj._frame.focusing = True

        for _ in range(50):
            field._insert_newline()
            if field.scroll_v < 0:
                break

        row, _ = field._cursor_positions[field._display_cursor_index]
        cursor_top = field.text_obj.pos.y + row * field.text_obj.font.get_linesize()
        cursor_bottom = cursor_top + field.text_obj.font.get_linesize()
        viewport_bottom = (
            field.size.height - field._padding.bottom - field._get_border_width()
        )
        self.assertLess(field.scroll_v, 0)
        self.assertEqual(cursor_bottom, viewport_bottom)

    def test_text_input_keeps_small_content_at_the_top_left(self):
        GDK.mouse._pos = GDK.Vec2(10000, 10000)
        GDK.GUI.base.Frame._reset_g_flag()
        padding = GDK.Padding(4)
        border = GDK.Border(1, GDK.colors.WHITE)
        field = GDK.GUI.TextInput(
            0,
            0,
            300,
            400,
            "_",
            textAttributes=GDK.TextAttributes("consolas", 10, GDK.colors.WHITE),
            padding=padding,
            border=border,
            multiline=True,
        )

        self.assertEqual(field.scroll_h, 0)
        self.assertEqual(field.scroll_v, 0)
        self.assertEqual(
            field.text_obj.pos.tuple,
            (padding.left + border.width, padding.top + border.width),
        )

    def test_single_line_text_input_moves_and_regains_focus_with_scrolling(self):
        GDK.mouse._pos = GDK.Vec2(10000, 10000)
        GDK.GUI.base.Frame._reset_g_flag()
        field = GDK.GUI.TextInput(
            0,
            0,
            40,
            30,
            "a" * 20,
            textAttributes=GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
        )
        field.update()

        self.assertIsNotNone(field.h_scrollBar_obj)
        content_click = field.abs_pos + GDK.Vec2(10, 10)
        scrollbar_click = field.abs_pos + GDK.Vec2(10, 29)
        self.assertTrue(field.collide_pos(content_click))
        self.assertFalse(field.collide_pos(scrollbar_click))

        GDK.mouse._pos = content_click
        GDK.GUI.base.Frame._reset_g_flag()
        field.update()
        GDK.event.EventManager.eventQueue = [
            pygame.event.Event(
                pygame.MOUSEBUTTONDOWN,
                {"button": pygame.BUTTON_LEFT, "pos": content_click.tuple},
            )
        ]
        GDK.event.EventManager.dispatch()
        self.assertTrue(field._has_focus())

        GDK.event.EventManager.eventQueue = [
            pygame.event.Event(
                pygame.KEYDOWN,
                {
                    "key": pygame.K_LEFT,
                    "mod": 0,
                    "unicode": "",
                    "scancode": 0,
                    "repeat": False,
                },
            )
        ]
        GDK.event.EventManager.dispatch()
        self.assertEqual(field._cursor_index, len(field.text) - 1)

        GDK.event.EventManager.eventQueue = [
            pygame.event.Event(
                pygame.KEYDOWN,
                {
                    "key": pygame.K_RIGHT,
                    "mod": 0,
                    "unicode": "",
                    "scancode": 0,
                    "repeat": False,
                },
            )
        ]
        GDK.event.EventManager.dispatch()
        self.assertEqual(field._cursor_index, len(field.text))

        GDK.mouse._pos = GDK.Vec2(10000, 10000)
        GDK.GUI.base.Frame._reset_g_flag()
        field.update()
        GDK.event.EventManager.eventQueue = [
            pygame.event.Event(
                pygame.MOUSEBUTTONDOWN,
                {"button": pygame.BUTTON_LEFT, "pos": GDK.mouse._pos.tuple},
            )
        ]
        GDK.event.EventManager.dispatch()
        self.assertFalse(field._has_focus())

        GDK.mouse._pos = content_click
        GDK.GUI.base.Frame._reset_g_flag()
        field.update()
        GDK.event.EventManager.eventQueue = [
            pygame.event.Event(
                pygame.MOUSEBUTTONDOWN,
                {"button": pygame.BUTTON_LEFT, "pos": content_click.tuple},
            )
        ]
        GDK.event.EventManager.dispatch()
        self.assertTrue(field._has_focus())

        GDK.mouse._pos = GDK.Vec2(10000, 10000)
        GDK.GUI.base.Frame._reset_g_flag()

    def test_text_input_draws_and_blinks_its_caret(self):
        field = GDK.GUI.TextInput(
            0,
            0,
            100,
            30,
            "",
            textAttributes=GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
        )
        field.text_obj._frame.focusing = True
        field._cursor_visible = True
        field.draw()

        self.assertNotEqual(field.text_obj.surface.get_at((0, 0)).a, 0)

        field._cursor_visible = False
        field.text_obj.set_dirty()
        field.set_dirty()
        field.draw()

        self.assertEqual(field.text_obj.surface.get_at((0, 0)).a, 0)

    def test_text_input_caret_stays_within_its_newline_row(self):
        field = GDK.GUI.TextInput(
            0,
            0,
            100,
            60,
            "a\n\nb",
            textAttributes=GDK.TextAttributes("msgothic", 10, GDK.colors.WHITE),
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
            multiline=True,
        )
        field.text_obj._frame.focusing = True
        field._cursor_focused = True
        field._cursor_visible = True
        field._move_cursor(2)
        field.draw()

        row, x = field._cursor_positions[field._display_cursor_index]
        row_height = field.text_obj.font.get_linesize()
        cursor_start = row * row_height
        cursor_end = cursor_start + row_height
        self.assertTrue(
            all(
                field.text_obj.surface.get_at((x, y)).a
                for y in range(cursor_start, cursor_end)
            )
        )
        self.assertEqual(field.text_obj.surface.get_at((x, cursor_end)).a, 0)

    def test_text_input_displays_ime_composition_before_commit(self):
        field = GDK.GUI.TextInput(
            0,
            0,
            120,
            40,
            "abcd",
            textAttributes=GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
        )
        field.text_obj._frame.focusing = True
        field._cursor_focused = True
        field._cursor_visible = True
        field._move_cursor(2)
        GDK.event.EventManager.eventQueue = [
            pygame.event.Event(
                pygame.TEXTEDITING,
                {"text": "かな", "start": 1, "length": 0},
            )
        ]
        GDK.event.EventManager.dispatch()

        self.assertEqual(field.text, "abcd")
        self.assertEqual(field.text_obj._text, "abかなcd")
        self.assertEqual(field._display_cursor_index, 3)
        field.draw()

        underline_y = min(
            field.text_obj.surface.get_height() - 1,
            field.text_obj.font.get_ascent() + 1,
        )
        composition_start_x = field._line_advances("ab")[-1]
        self.assertEqual(
            field.text_obj.surface.get_at((composition_start_x, underline_y))[:3],
            GDK.colors.WHITE,
        )

        GDK.event.EventManager.eventQueue = [
            pygame.event.Event(
                pygame.TEXTEDITING,
                {"text": "仮名", "start": 0, "length": 2},
            )
        ]
        GDK.event.EventManager.dispatch()
        self.assertEqual(field.text, "abcd")
        self.assertEqual(field.text_obj._text, "ab仮名cd")
        self.assertEqual(field._composition_length, 2)
        field.draw()
        self.assertEqual(
            field.text_obj.surface.get_at(
                (composition_start_x, max(0, underline_y - 2))
            )[:3],
            GDK.colors.WHITE,
        )

        field.on_textinput(type("TextEvent", (), {"text": "漢字"})())
        self.assertEqual(field.text, "ab漢字cd")
        self.assertEqual(field._composition_text, "")

    def test_text_input_moves_and_edits_cursor_by_keyboard_and_mouse(self):
        field = GDK.GUI.TextInput(
            0,
            0,
            120,
            60,
            "abcd\nefgh",
            textAttributes=GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
            multiline=True,
        )
        field.text_obj._frame.focusing = True
        field._move_cursor(2)
        GDK.event.EventManager.eventQueue = [
            pygame.event.Event(
                pygame.KEYDOWN,
                {
                    "key": pygame.K_DOWN,
                    "mod": 0,
                    "unicode": "",
                    "scancode": 0,
                    "repeat": False,
                },
            )
        ]
        GDK.event.EventManager.dispatch()
        self.assertEqual(field._cursor_index, 7)
        self.assertEqual(field._display_cursor_index, 7)
        GDK.event.EventManager.eventQueue = [
            pygame.event.Event(
                pygame.KEYDOWN,
                {
                    "key": pygame.K_LEFT,
                    "mod": 0,
                    "unicode": "",
                    "scancode": 0,
                    "repeat": False,
                },
            )
        ]
        GDK.event.EventManager.dispatch()
        self.assertEqual(field._cursor_index, 6)
        self.assertEqual(field._display_cursor_index, 6)
        field.draw()
        cursor_row, cursor_x = field._cursor_positions[field._display_cursor_index]
        rendered_surface = field.text_obj._rendered_text_surface
        text_surface = field.text_obj.text_surface
        cursor_x += (rendered_surface.get_width() - text_surface.get_width()) // 2
        cursor_y = (
            rendered_surface.get_height() - text_surface.get_height()
        ) // 2 + cursor_row * field.text_obj.font.get_linesize()
        self.assertTrue(
            all(
                field.text_obj.surface.get_at((cursor_x, y))[:3] == GDK.colors.WHITE
                for y in range(
                    cursor_y,
                    min(
                        cursor_y + field.text_obj.font.get_linesize(),
                        field.text_obj.surface.get_height(),
                    ),
                )
            )
        )
        field.on_textinput(type("TextEvent", (), {"text": "X"})())
        self.assertEqual(field.text, "abcd\neXfgh")
        field.on_backspace(None)
        self.assertEqual(field.text, "abcd\nefgh")
        self.assertEqual(field._cursor_index, 6)

        text_origin = field.abs_pos + field.text_obj.pos
        click_position = text_origin + GDK.Vec2(
            field.text_obj.font.size("ef")[0],
            field.text_obj.font.get_linesize() + 1,
        )
        GDK.mouse._pos = click_position
        GDK.mouse._pressedButton = GDK.mouse.MouseButtonData(
            True,
            False,
            False,
            False,
            False,
        )
        GDK.GUI.base.Frame._reset_g_flag()
        field._text_input_started = True
        field.update()
        self.assertEqual(field._cursor_index, field._display_cursor_index)
        GDK.mouse._pressedButton = GDK.mouse.MouseButtonData(
            False,
            False,
            False,
            False,
            False,
        )
        self.assertEqual(field._cursor_index, 7)

        wrapped = GDK.GUI.TextInput(
            0,
            0,
            40,
            70,
            "abcdefgh",
            textAttributes=GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
            multiline=True,
        )
        wrapped.text_obj._frame.focusing = True
        wrapped._move_cursor(len(wrapped.text))
        wrapped.on_up(None)
        self.assertEqual(wrapped._cursor_index, 3)

    def test_text_input_selects_copies_and_pastes_text(self):
        field = GDK.GUI.TextInput(
            0,
            0,
            120,
            30,
            "abcd",
            textAttributes=GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
        )
        field.text_obj._frame.focusing = True
        field._move_cursor(1)
        shift_event = type("KeyEvent", (), {"mod": pygame.KMOD_SHIFT})()
        command_event = type("KeyEvent", (), {"mod": pygame.KMOD_CTRL})()
        field.on_right(shift_event)
        field.on_right(shift_event)

        self.assertEqual(field._get_selection_range(), (1, 3))
        field.draw()
        selection_x = round(field.text_obj.pos.x + field._line_advances("a")[-1])
        selection_y = round(field.text_obj.pos.y)
        self.assertEqual(
            field.surface.get_at((selection_x, selection_y))[:3],
            (70, 120, 220),
        )

        field.on_copy(command_event)
        self.assertEqual(pygame.scrap.get_text(), "bc")
        pygame.scrap.put_text("XY")
        field.on_paste(command_event)
        self.assertEqual(field.text, "aXYd")
        self.assertEqual(field._cursor_index, 3)
        self.assertIsNone(field._get_selection_range())

        field.on_select_all(command_event)
        self.assertEqual(field._get_selection_range(), (0, len(field.text)))
        field.on_backspace(None)
        self.assertEqual(field.text, "")
        field.text_obj._frame.focusing = False

    def test_text_input_selects_text_with_mouse_drag(self):
        field = GDK.GUI.TextInput(
            0,
            0,
            120,
            30,
            "abcd",
            textAttributes=GDK.TextAttributes("consolas", 14, GDK.colors.WHITE),
            padding=GDK.Padding(0),
            border=GDK.Border(0, GDK.colors.WHITE),
        )
        field._frame.focusing = True
        field.text_obj._frame.focusing = True
        field._text_input_started = True
        text_origin = field.abs_pos + field.text_obj.pos
        start = text_origin + GDK.Vec2(field._line_advances("a")[-1], 5)
        end = text_origin + GDK.Vec2(field._line_advances("abc")[-1], 5)
        GDK.mouse._pos = start
        GDK.mouse._pressedButton = GDK.mouse.MouseButtonData(
            True,
            False,
            False,
            False,
            False,
        )
        field.update()

        GDK.mouse._pos = end
        field.update()

        self.assertEqual(field._get_selection_range(), (1, 3))
        GDK.mouse._pressedButton = GDK.mouse.MouseButtonData(
            False,
            False,
            False,
            False,
            False,
        )
        GDK.mouse._pos = GDK.Vec2(10000, 10000)
        field._frame.focusing = False
        field.text_obj._frame.focusing = False
        GDK.GUI.base.Frame._reset_g_flag()

    def test_link_label_switches_text_cache_on_hover_changes(self):
        normal_style = GDK.TextAttributes("consolas", 18, GDK.colors.WHITE)
        hovered_style = GDK.TextAttributes("consolas", 18, (0, 255, 255))
        label = GDK.GUI.LinkLabel(
            0,
            0,
            "link",
            normal_style,
            hovered_textAttributes=hovered_style,
            padding=GDK.Padding(0),
        )
        label.draw()

        GDK.mouse._pos = label.abs_pos + GDK.Vec2(
            label.size.width / 2,
            label.size.height / 2,
        )
        GDK.GUI.base.Frame._reset_g_flag()
        label.update()
        self.assertTrue(label._frame.hovering)
        label.draw()
        self.assertIs(label._rendered_attributes, hovered_style)

        GDK.mouse._pos = GDK.Vec2(10000, 10000)
        GDK.GUI.base.Frame._reset_g_flag()
        label.update()
        self.assertFalse(label._frame.hovering)
        label.draw()
        self.assertIs(label._rendered_attributes, normal_style)


if __name__ == "__main__":
    unittest.main()
