# Copyright (C) 2026 Sheaf contributors
#
# pdfarranger is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program; if not, write to the Free Software Foundation, Inc.,
# 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.

"""The dialog widgets and the values they hand back."""

import unittest

from sheaf.core import Dims, Page, Sides


class TestPageRangeParsing(unittest.TestCase):
    def parse(self, text, count=10):
        from sheaf.dialogs import parse_page_range

        return parse_page_range(text, count)

    def test_single_numbers(self):
        self.assertEqual(self.parse("1,3,5"), [0, 2, 4])

    def test_ranges(self):
        self.assertEqual(self.parse("5-7"), [4, 5, 6])

    def test_mixed_example_from_the_hint(self):
        self.assertEqual(self.parse("1,3,5-7,9"), [0, 2, 4, 5, 6, 8])

    def test_whitespace_and_duplicates(self):
        self.assertEqual(self.parse(" 1 , 1 , 2 "), [0, 1])

    def test_reversed_range_is_accepted(self):
        self.assertEqual(self.parse("7-5"), [4, 5, 6])

    def test_out_of_range_is_dropped(self):
        self.assertEqual(self.parse("9-20", count=10), [8, 9])

    def test_rubbish_is_ignored(self):
        self.assertEqual(self.parse("abc,,-,2"), [1])

    def test_empty(self):
        self.assertEqual(self.parse(""), [])

class TestPaperSizeWidget(unittest.TestCase):
    def widget(self, size=None):
        from sheaf.dialogs import PaperSizeWidget

        return PaperSizeWidget(size)

    def test_defaults_to_a4_when_no_size_given(self):
        w = self.widget()
        self.assertAlmostEqual(w.width.value(), 210.0, places=1)
        self.assertAlmostEqual(w.height.value(), 297.0, places=1)

    def test_recognises_a_known_paper_size(self):
        w = self.widget((210.0, 297.0))
        self.assertEqual(w.combo.currentText(), "A4")

    def test_custom_size_selects_custom(self):
        w = self.widget((123.0, 456.0))
        self.assertEqual(w.combo.currentIndex(), 0)

    def test_choosing_a_preset_sets_the_values(self):
        w = self.widget((123.0, 456.0))
        w.combo.setCurrentIndex(1 + [p[0] for p in
                                     __import__("sheaf.dialogs",
                                                fromlist=["x"]).PAPER_SIZES].index("A3"))
        self.assertAlmostEqual(w.width.value(), 297.0, places=1)
        self.assertAlmostEqual(w.height.value(), 420.0, places=1)

    def test_orientation_swaps_the_sides(self):
        w = self.widget((210.0, 297.0))
        w.landscape.setChecked(True)
        self.assertAlmostEqual(w.width.value(), 297.0, places=1)
        self.assertAlmostEqual(w.height.value(), 210.0, places=1)

    def test_aspect_lock_drives_the_other_side(self):
        w = self.widget((100.0, 200.0))
        self.assertTrue(w.lock_ratio.isChecked())
        w.width.setValue(150.0)
        self.assertAlmostEqual(w.height.value(), 300.0, places=1)

    def test_points_conversion(self):
        w = self.widget((25.4, 25.4))
        size = w.size_points()
        self.assertAlmostEqual(size.width, 72.0, places=3)
        self.assertAlmostEqual(size.height, 72.0, places=3)

class TestPhase2DialogValues(unittest.TestCase):
    """Dialogs are modal, so drive the widgets and read value() directly."""

    def test_crop_dialog_returns_fractions(self):
        from sheaf.dialogs import CropHideDialog

        d = CropHideDialog(Sides(), hide=False)
        d.spins["left"].setValue(10.0)
        d.spins["bottom"].setValue(25.0)
        sides = d.value()
        self.assertAlmostEqual(sides.left, 0.10, places=6)
        self.assertAlmostEqual(sides.bottom, 0.25, places=6)

    def test_crop_dialog_prefills_from_the_page(self):
        from sheaf.dialogs import CropHideDialog

        d = CropHideDialog(Sides(0.1, 0.2, 0.3, 0.4), hide=True)
        self.assertAlmostEqual(d.spins["right"].value(), 20.0, places=3)

    def test_crop_dialog_rejects_cropping_everything_away(self):
        from sheaf.dialogs import CropHideDialog

        d = CropHideDialog(Sides(), hide=False)
        d.spins["left"].setValue(60.0)
        d.spins["right"].setValue(50.0)
        self.assertIsNone(d.value(), "a page cropped to nothing must be refused")

    def test_crop_dialog_uniform_mirrors_all_sides(self):
        from sheaf.dialogs import CropHideDialog

        d = CropHideDialog(Sides(), hide=False)
        d.spins["left"].setValue(12.0)
        d.uniform.setChecked(True)
        sides = d.value()
        self.assertEqual(len(set(round(s, 6) for s in sides)), 1)

    def test_scale_dialog_relative_mode(self):
        from sheaf.dialogs import ScaleDialog

        page = Page(1, 1, "a.pdf", size_orig=Dims(612, 792))
        d = ScaleDialog(page)
        d.rel_radio.setChecked(True)
        d.percent.setValue(150.0)
        target, mode = d.value()
        self.assertEqual(mode, ScaleDialog.MODE_SCALE)
        self.assertAlmostEqual(target, 1.5, places=6)

    def test_scale_dialog_fit_mode_returns_points(self):
        from sheaf.dialogs import ScaleDialog

        page = Page(1, 1, "a.pdf", size_orig=Dims(612, 792))
        d = ScaleDialog(page)
        d.fit_radio.setChecked(True)
        d.paper.lock_ratio.setChecked(False)
        d.paper.width.setValue(210.0)
        d.paper.height.setValue(297.0)
        target, mode = d.value()
        self.assertEqual(mode, ScaleDialog.MODE_SCALE)
        self.assertAlmostEqual(target.width, 595.27, places=1)

    def test_split_dialog_defaults_to_two_columns(self):
        from sheaf.dialogs import SplitDialog

        self.assertEqual(SplitDialog().value(), (2, 1))

    def test_merge_dialog_offsets(self):
        from sheaf.dialogs import MergeDialog

        d = MergeDialog("UNDERLAY")
        laypos, offset, rescale = d.value()
        self.assertEqual(laypos, "UNDERLAY")
        self.assertEqual(offset, (0.5, 0.5))
        self.assertAlmostEqual(rescale, 1.0, places=6)

class TestPreferencesDialogWidget(unittest.TestCase):
    def test_reads_back_what_it_was_given(self):
        from sheaf.dialogs import PreferencesDialog

        given = {"language": "fr", "theme": "light", "print/scale-mode": "actual",
                 "print/auto-rotate": False,
                 "export/preserve-first-document": True,
                 "image/ppi": 200, "image/greyscale": True}
        d = PreferencesDialog(given, [])
        out = d.value()
        for key, expected in given.items():
            self.assertEqual(out[key], expected, key)

    def test_unknown_language_falls_back_to_system(self):
        from sheaf.dialogs import PreferencesDialog

        d = PreferencesDialog({"language": "xx"}, [])
        self.assertEqual(d.value()["language"], "")

    def test_preferences_reports_no_shortcut_changes_by_default(self):
        from PySide6.QtGui import QAction, QKeySequence

        from sheaf.dialogs import PreferencesDialog

        action = QAction("&Duplicate")
        action.setObjectName("duplicate")
        action.setShortcut(QKeySequence("Ctrl+D"))
        d = PreferencesDialog({}, [action])
        self.assertEqual(d.value()["shortcuts"], {},
                         "untouched shortcuts must not be rewritten")

class TestShortcutsDialog(unittest.TestCase):
    """Shortcuts live in their own scrollable window (60+ actions)."""

    def actions(self):
        from PySide6.QtGui import QAction, QKeySequence

        made = []
        for name, label, keys in (("duplicate", "&Duplicate", "Ctrl+D"),
                                  ("delete", "&Delete", "Del"),
                                  ("save", "&Save", "Ctrl+S")):
            action = QAction(label)
            action.setObjectName(name)
            action.setShortcut(QKeySequence(keys))
            made.append(action)
        return made

    def test_lists_every_action_with_its_current_binding(self):
        from sheaf.dialogs import ShortcutsDialog

        d = ShortcutsDialog(self.actions())
        self.assertEqual(set(d.edits), {"duplicate", "delete", "save"})
        self.assertEqual(d.edits["duplicate"].keySequence().toString(), "Ctrl+D")

    def test_editing_a_binding_is_reported(self):
        from PySide6.QtGui import QKeySequence

        from sheaf.dialogs import ShortcutsDialog

        d = ShortcutsDialog(self.actions())
        d.edits["duplicate"].setKeySequence(QKeySequence("Ctrl+J"))
        self.assertEqual(d.value()["duplicate"], "Ctrl+J")

    def test_clearing_a_binding_drops_it(self):
        from sheaf.dialogs import ShortcutsDialog

        d = ShortcutsDialog(self.actions())
        d.edits["delete"].clear()
        self.assertNotIn("delete", d.value())

    def test_reset_clears_everything(self):
        from sheaf.dialogs import ShortcutsDialog

        d = ShortcutsDialog(self.actions())
        d._clear_all()
        self.assertEqual(d.value(), {})

    def test_duplicate_actions_are_listed_once(self):
        """The same action can sit in a menu and a context menu."""
        from sheaf.dialogs import ShortcutsDialog

        actions = self.actions()
        d = ShortcutsDialog(actions + actions)
        self.assertEqual(len(d.edits), 3)

    def test_overrides_take_precedence_over_the_action(self):
        from sheaf.dialogs import ShortcutsDialog

        d = ShortcutsDialog(self.actions(), {"duplicate": "Ctrl+9"})
        self.assertEqual(d.edits["duplicate"].keySequence().toString(), "Ctrl+9")

    def test_body_is_scrollable(self):
        from PySide6.QtWidgets import QScrollArea

        from sheaf.dialogs import ShortcutsDialog

        d = ShortcutsDialog(self.actions())
        self.assertTrue(d.findChildren(QScrollArea),
                        "the list must scroll; there are sixty-odd actions")


if __name__ == "__main__":
    unittest.main()

class TestHelpDialog(unittest.TestCase):
    """The in-app user guide replaces the man page."""

    def test_sections_are_present(self):
        from sheaf.dialogs import help_sections

        headings = [heading for heading, _body in help_sections()]
        self.assertIn("Description", headings)
        self.assertIn("Mouse", headings)
        self.assertIn("Credits", headings)

    def test_every_section_has_content(self):
        from sheaf.dialogs import help_sections

        for heading, body in help_sections():
            self.assertTrue(body, f"{heading} has no text")

    def test_documents_the_mouse_gestures(self):
        """These are the least discoverable part of the app; help must cover them."""
        from sheaf.dialogs import help_sections

        text = " ".join(t for _h, body in help_sections() for t in body)
        for gesture in ("Ctrl + scroll", "Shift + scroll", "Alt + scroll",
                        "Double-click"):
            self.assertIn(gesture, text)

    def test_documents_the_duplex_scan_workflow(self):
        from sheaf.dialogs import help_sections

        text = " ".join(t for _h, body in help_sections() for t in body)
        self.assertIn("Reverse Order", text)
        self.assertIn("double-sided", text)

    def test_renders_as_html(self):
        from sheaf.dialogs import HelpDialog

        dialog = HelpDialog()
        self.addCleanup(dialog.close)
        body = dialog.browser.toPlainText()
        self.assertIn("PDF Arranger", body)
        self.assertGreater(len(body), 500)

    def test_help_action_opens_it_non_modally(self):
        from sheaf.mainwindow import MainWindow

        win = MainWindow()
        self.addCleanup(win.close)
        win.show_help()
        self.assertIsNotNone(win._help_dialog)
        self.assertFalse(win._help_dialog.isModal(),
                         "help should be readable while working")
        # Opening twice reuses the same window rather than stacking them up.
        first = win._help_dialog
        win.show_help()
        self.assertIs(win._help_dialog, first)


class TestReleaseNotesDialog(unittest.TestCase):
    """Help > Release Notes, shown from docs/ReleaseNotes.md."""

    def test_fills_the_version_and_build(self):
        # Numbers no release will have, so a match cannot come from the file.
        from sheaf.app import release_notes_path
        from sheaf.dialogs import ReleaseNotesDialog

        dialog = ReleaseNotesDialog(release_notes_path(), "9.8.7", "654")
        self.addCleanup(dialog.close)
        text = dialog.browser.toPlainText()
        self.assertIn("Version 9.8.7 · Build 654", text)
        self.assertNotIn("{{", text)


class TestShortcutOrdering(unittest.TestCase):
    """The editor listed 73 actions in QObject construction order.

    findChildren(QAction) returns children in the order they were built, not
    menu order, so the list was unscannable: submenu entries scattered through
    it and no relationship to where a command lives.
    """

    def setUp(self):
        from sheaf.mainwindow import MainWindow

        self.win = MainWindow()

    def tearDown(self):
        self.win.modified = False
        self.win.close()

    def test_groups_follow_the_menu_bar(self):
        titles = [t for t, _actions in self.win._shortcut_groups()]
        self.assertEqual(titles,
                         ["File", "Edit", "Page", "Arrange", "View", "Help"])

    def test_first_group_starts_with_the_first_menu_entry(self):
        _title, actions = self.win._shortcut_groups()[0]
        self.assertEqual(actions[0].text().replace("&", ""), "New Window")

    def test_submenu_entries_are_included(self):
        """Paste As Odd Pages lives in a submenu and must still be rebindable."""
        labels = [a.text().replace("&", "") for a in self.win._shortcut_actions()]
        self.assertIn("Paste As Odd Pages", labels)
        self.assertIn("Export Selection to PNG Images…", labels)

    def test_no_duplicates(self):
        names = [a.objectName() or a.text() for a in self.win._shortcut_actions()]
        self.assertEqual(len(names), len(set(names)))

    def test_dialog_renders_the_groups(self):
        from sheaf.dialogs import ShortcutsDialog

        groups = self.win._shortcut_groups()
        dialog = ShortcutsDialog(groups)
        self.assertEqual(len(dialog.edits), sum(len(a) for _t, a in groups))

    def test_dialog_still_accepts_a_flat_list(self):
        from sheaf.dialogs import ShortcutsDialog

        actions = self.win._shortcut_actions()
        dialog = ShortcutsDialog(actions)
        self.assertEqual(len(dialog.edits), len(actions))


class TestHelpCoversWhatWasBuilt(unittest.TestCase):
    """The guide has to keep up with the application.

    It had fallen a long way behind: bookmark editing, text selection, link
    following, the caret and the arrow-key table were all shipped and none of
    them were mentioned, while the guide still said editing commands are
    disabled while reading -- which stopped being true when bookmarks became
    editable there and nowhere else. These are the claims worth pinning, so the
    next feature does not quietly go undocumented too.
    """

    def text(self):
        from sheaf.dialogs import help_sections

        return " ".join(t for _h, body in help_sections() for t in body)

    def headings(self):
        from sheaf.dialogs import help_sections

        return [heading for heading, _body in help_sections()]

    def test_reading_comes_before_arranging(self):
        """It is the mode the application opens in."""
        headings = self.headings()
        self.assertLess(headings.index("Reading"),
                        headings.index("Arranging pages"))

    def test_the_two_moving_around_sections_are_distinguishable(self):
        headings = self.headings()
        self.assertIn("Moving around a document", headings)
        self.assertIn("Moving around the grid", headings)

    def test_bookmark_editing_is_documented(self):
        text = self.text()
        for command in ("Add Bookmark Here", "Add Child Bookmark Here",
                        "Re-home to This Page", "Delete with Children",
                        "Delete Dangling Bookmarks", "Expand All Children"):
            self.assertIn(command, text, f"{command} is not in the guide")

    def test_dangling_bookmarks_are_explained(self):
        """Greyed-out entries need explaining or they look like a fault."""
        text = self.text()
        self.assertIn("greyed out", text)
        self.assertIn("Re-home", text)

    def test_text_selection_is_documented(self):
        text = self.text()
        for gesture in ("Double-click", "Shift+click", "text cursor"):
            self.assertIn(gesture, text)

    def test_the_arrow_key_table_is_a_table(self):
        """It is a grid of chords and reads badly as sentences."""
        from sheaf.dialogs import help_sections

        tables = [t for _h, body in help_sections() for t in body
                  if t.lstrip().startswith("<table")]
        self.assertEqual(len(tables), 1)
        for chord in ("Option + arrow", "Shift + arrow", "Command + ← →"):
            self.assertIn(chord, tables[0])

    def test_a_table_is_not_wrapped_in_a_paragraph(self):
        """Nesting a block inside <p> renders unpredictably."""
        from sheaf.dialogs import HelpDialog

        dialog = HelpDialog()
        self.addCleanup(dialog.close)
        self.assertNotIn("<p><table", dialog._html())

    def test_link_following_is_documented(self):
        text = self.text()
        self.assertIn("Copy Link Address", text)
        self.assertIn("mailto", text)

    def test_it_no_longer_claims_editing_is_disabled_outright(self):
        """Bookmarks are edited in read mode and nowhere else."""
        text = self.text()
        self.assertIn("bookmarks are the exception", text.lower())

    def test_the_move_commands_and_their_reason_are_documented(self):
        text = self.text()
        self.assertIn("Move to Page", text)
        self.assertIn("bookmarks", text)

    def test_read_mode_is_described_as_the_default(self):
        self.assertIn("opens in <b>read mode</b>", self.text())


class TestCompressDialog(unittest.TestCase):
    """A level for most people, fields for the rest, and the fields win."""

    def dialog(self, images=12, size=8_090_000):
        from sheaf.dialogs import CompressDialog

        return CompressDialog(images, size)

    def assertSame(self, settings, preset):
        """Equivalent, not identical.

        A preset leaves `above` as None, meaning "1.5x the target"; the dialog
        has to hand back the number the user can see and edit. Comparing the
        dataclasses directly calls those two different, which they are not.
        """
        self.assertEqual(settings.ppi, preset.ppi)
        self.assertEqual(settings.quality, preset.quality)
        self.assertEqual(settings.greyscale, preset.greyscale)
        self.assertEqual(settings.threshold, preset.threshold)

    def test_it_opens_on_balanced(self):
        from sheaf import compress

        d = self.dialog()
        self.assertEqual(d.preset.currentData(), compress.BALANCED)
        self.assertSame(d.value(), compress.PRESETS[compress.BALANCED])

    def test_a_preset_fills_the_fields(self):
        from sheaf import compress

        d = self.dialog()
        d.preset.setCurrentIndex(d.preset.findData(compress.SCREEN))
        self.assertEqual(d.ppi.value(), 100)
        self.assertEqual(d.quality.value(), 60)
        self.assertSame(d.value(), compress.PRESETS[compress.SCREEN])

    def test_editing_a_field_moves_the_combo_to_custom(self):
        d = self.dialog()
        d.quality.setValue(42)
        self.assertEqual(d.preset.currentData(), "")
        self.assertEqual(d.value().quality, 42)

    def test_returning_to_a_preset_s_numbers_names_it_again(self):
        """Otherwise the combo says Custom about a preset's own settings."""
        from sheaf import compress

        d = self.dialog()
        d.quality.setValue(42)
        d.quality.setValue(75)
        self.assertEqual(d.preset.currentData(), compress.BALANCED)

    def test_print_keeps_the_resolution(self):
        from sheaf import compress

        d = self.dialog()
        d.preset.setCurrentIndex(d.preset.findData(compress.PRINT))
        self.assertEqual(d.ppi.value(), d.UNCHANGED)
        self.assertIsNone(d.value().ppi)
        self.assertEqual(d.ppi.text(), d.ppi.specialValueText())

    def test_the_threshold_is_dead_while_no_resolution_is_targeted(self):
        d = self.dialog()
        self.assertTrue(d.above.isEnabled())
        d.ppi.setValue(d.UNCHANGED)
        self.assertFalse(d.above.isEnabled())

    def test_it_says_what_is_there_before_anything_is_chosen(self):
        """The one line that stops a compressor reading as broken."""
        from PySide6.QtWidgets import QLabel

        d = self.dialog(images=34, size=8_090_000)
        labels = [w.text() for w in d.findChildren(QLabel)]
        self.assertTrue(any("34" in text and "8.1 MB" in text
                            for text in labels), labels)
