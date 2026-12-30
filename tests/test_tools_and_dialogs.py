# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Tests unitaires pour les dialogues d'erreur, veille Windows et outils."""

import os
import tempfile
import tkinter as tk
import unittest
from unittest.mock import MagicMock, patch
from desktop_app_kit import (
    ScrollablePageContainer,
    SystemSleepInhibitor,
    load_saved_ui_font_scale,
    make_card,
    make_widget_keyboard_accessible,
    save_ui_font_scale,
    show_startup_error_dialog,
    run_with_optional_error_dialog,
)
from desktop_app_kit.desktop_shortcut import DesktopShortcutInstaller
from desktop_app_kit.table_helpers import _popup_context_menu
from tools import check_code_rules, run_tests_clip


class TestToolsAndDialogs(unittest.TestCase):
    """Vérifie le dialogue d'erreur, SystemSleepInhibitor et check_code_rules."""

    def test_startup_error_dialog_and_wrapper(self) -> None:
        """Vérifie l'affichage et la capture d'erreur critique au démarrage."""
        with tempfile.TemporaryDirectory() as tmp:
            fake_ico: str = os.path.join(tmp, "app.ico")
            with open(fake_ico, "wb") as f_ico:
                f_ico.write(b"not-an-ico")
            with patch.object(tk.Tk, "mainloop", new=lambda _self: None):
                show_startup_error_dialog(
                    RuntimeError("boom"),
                    "trace details",
                    app_title="Demo",
                    ico_path=fake_ico,
                )
                rc_err: int = run_with_optional_error_dialog(
                    lambda: (_ for _ in ()).throw(ValueError("bad")),
                    enable_gui_errors=True,
                    app_title="Demo",
                )
                self.assertEqual(rc_err, 1)

    def test_sleep_inhibitor_windows_branch(self) -> None:
        """Vérifie la branche Windows de SystemSleepInhibitor."""
        fake_kernel = MagicMock()
        fake_kernel.SetThreadExecutionState.side_effect = [0, 1, 1, 1]
        with (
            patch("desktop_app_kit.power_manager.os.name", "nt"),
            patch(
                "desktop_app_kit.power_manager.ctypes.windll", create=True
            ) as mock_windll,
        ):
            mock_windll.kernel32 = fake_kernel
            with SystemSleepInhibitor(enabled=True, refresh_interval=0.05) as inh:
                self.assertTrue(inh._win_active)
                self.assertIsNotNone(inh._heartbeat_thread)
                self.assertTrue(inh.enabled)
            self.assertFalse(inh._win_active)

    def test_sleep_inhibitor_linux_branch(self) -> None:
        """Vérifie la branche Linux de SystemSleepInhibitor."""
        fake_proc = MagicMock()
        fake_proc.wait.side_effect = RuntimeError("timeout")
        with (
            patch("desktop_app_kit.power_manager.os.name", "posix"),
            patch("desktop_app_kit.power_manager.sys.platform", "linux"),
            patch(
                "desktop_app_kit.power_manager.shutil.which",
                return_value="/usr/bin/systemd-inhibit",
            ),
            patch(
                "desktop_app_kit.power_manager.subprocess.Popen", return_value=fake_proc
            ),
        ):
            with SystemSleepInhibitor(enabled=True) as inh_lin:
                self.assertIs(inh_lin._linux_proc, fake_proc)
                self.assertTrue(inh_lin.enabled)
                self.assertEqual(inh_lin.app_name, "desktop_app")
                self.assertFalse(inh_lin._win_active)
            self.assertIsNone(inh_lin._linux_proc)

    def test_scroll_events_popup_menu_and_theme_edge_cases(self) -> None:
        """Vérifie le défilement, le menu contextuel et les cas limites du thème."""
        root = tk.Tk()
        root.withdraw()
        try:
            sc = ScrollablePageContainer(root, bg_color="#ffffff")
            sc.pack()
            ev = MagicMock(delta=120)
            self.assertEqual(sc._on_shift_wheel(ev), "break")
            plain_card = make_card(root)
            self.assertIsNotNone(plain_card)
            bad_w = MagicMock(configure=MagicMock(side_effect=tk.TclError("no")))
            make_widget_keyboard_accessible(bad_w)
            with patch.object(tk.Menu, "tk_popup", new=lambda _self, _x, _y: None):
                items = [("Item 1", lambda: None), None, ("Item 2", lambda: None)]
                _popup_context_menu(root, items, 10, 10)  # type: ignore[arg-type]
                self.assertIsNotNone(getattr(root, "_active_row_menu", None))
                setattr(root, "_active_row_menu", None)
        finally:
            root.update()
            root.destroy()
        save_ui_font_scale("", 1.2)
        with tempfile.TemporaryDirectory() as tmp:
            bad_prefs: str = os.path.join(tmp, "bad.json")
            with open(bad_prefs, "w", encoding="utf-8") as f_bad:
                f_bad.write("{invalid")
            self.assertGreaterEqual(load_saved_ui_font_scale(bad_prefs), 0.85)
            save_ui_font_scale(bad_prefs, 1.2)
        self.assertTrue(os.path.isdir(DesktopShortcutInstaller.resolve_desktop_dir()))

    def test_tools_check_code_rules_and_runner(self) -> None:
        """Vérifie l'audit de code et la délégation CLI de run_tests_clip."""
        self.assertEqual(check_code_rules.main([]), 0)
        with patch.object(run_tests_clip, "run_cli", return_value=0) as mock_cli:
            rc = run_tests_clip.main(["--no-clipboard", "--audit-only"])
            self.assertEqual(rc, 0)
            mock_cli.assert_called_once()
        with tempfile.TemporaryDirectory() as tmp:
            bad_py: str = os.path.join(tmp, "bad.py")
            with open(bad_py, "w", encoding="utf-8") as f_out:
                f_out.write(f"def foo():\n    x = '{chr(96) * 3}'\n")
            errs = check_code_rules.check_file(bad_py)
            self.assertTrue(any("SPDX" in e for e in errs))
            self.assertTrue(any("backtick" in e for e in errs))
            self.assertEqual(
                check_code_rules.main(["--fix-spdx", "--fix-docstrings"]), 0
            )
            self.assertTrue(check_code_rules._auto_insert_missing_docstrings(bad_py))
