# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Tests unitaires pour app_icon, desktop_shortcut, power_manager et startup_error."""

import importlib
import os
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image
import desktop_app_kit.app_icon as _app_icon
from desktop_app_kit import (
    AppIconGenerator,
    DesktopShortcutInstaller,
    SystemSleepInhibitor,
    run_with_optional_error_dialog,
)


class TestOsAndIcons(unittest.TestCase):
    """Vérifie la génération d'icônes, raccourcis, veille OS et erreurs."""

    def test_export_icons_and_crop_source(self) -> None:
        """Vérifie la génération SVG/PNG/ICO vectorielle et depuis image source."""
        importlib.reload(_app_icon)
        with tempfile.TemporaryDirectory() as tmp:
            rendered = AppIconGenerator.render_vector_icon(size=64)
            self.assertEqual(rendered.size, (64, 64))
            png_p, ico_p = AppIconGenerator.export_icons(
                output_dir=tmp, base_name="demo"
            )
            self.assertTrue(os.path.isfile(png_p))
            self.assertTrue(os.path.isfile(ico_p))

            src_png: str = os.path.join(tmp, "source.png")
            img = Image.new("RGBA", (64, 64), (255, 255, 255, 255))
            for x in range(20, 44):
                for y in range(20, 44):
                    img.putpixel((x, y), (37, 99, 235, 255))
            img.save(src_png, format="PNG")
            png2, ico2 = AppIconGenerator.export_icons(
                output_dir=tmp, base_name="cropped", source_image=src_png
            )
            self.assertTrue(os.path.isfile(png2))
            self.assertTrue(os.path.isfile(ico2))

            busted: str = DesktopShortcutInstaller.prepare_cache_busted_ico(
                tmp, ico_p, prefix="demo_"
            )
            self.assertTrue(os.path.isfile(busted))
            busted2: str = DesktopShortcutInstaller.prepare_cache_busted_ico(
                tmp, ico_p, prefix="demo_"
            )
            self.assertTrue(os.path.isfile(busted2))

            desk_file: str = DesktopShortcutInstaller.create_linux_desktop_entry(
                desktop_dir=tmp,
                desktop_slug="demo-app",
                app_name="Demo App",
                exec_path=png_p,
                working_dir=tmp,
                png_path=png_p,
            )
            self.assertTrue(os.path.isfile(desk_file))

            with patch("desktop_app_kit.desktop_shortcut.subprocess.run"):
                lnk_p: str = DesktopShortcutInstaller.create_windows_shortcut(
                    desktop_dir=tmp,
                    shortcut_name="Demo",
                    target_path=png_p,
                    working_dir=tmp,
                    ico_path=ico_p,
                )
                self.assertTrue(lnk_p.endswith("Demo.lnk"))

    def test_sleep_inhibitor_and_error_runner(self) -> None:
        """Vérifie le contexte SystemSleepInhibitor et run_with_optional_error_dialog."""
        with SystemSleepInhibitor(enabled=False) as inh:
            self.assertFalse(inh.enabled)
        with (
            patch("desktop_app_kit.power_manager.shutil.which", return_value=""),
            patch("desktop_app_kit.power_manager.os.name", "posix"),
            patch("desktop_app_kit.power_manager.sys.platform", "linux"),
        ):
            with SystemSleepInhibitor(enabled=True) as inh_lin:
                self.assertTrue(inh_lin.enabled)
        rc_sync: int = run_with_optional_error_dialog(
            lambda: None, enable_gui_errors=False
        )
        self.assertEqual(rc_sync, 0)
        rc: int = run_with_optional_error_dialog(lambda: None, enable_gui_errors=True)
        self.assertEqual(rc, 0)
