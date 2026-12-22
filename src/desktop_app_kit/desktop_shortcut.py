# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Création de raccourcis bureau Windows (.lnk) et Linux (.desktop) avec icône."""

import hashlib
import os
import shutil
import stat
import subprocess
from typing import List


class DesktopShortcutInstaller:
    """Installe un raccourci bureau Windows (.lnk) ou Linux (.desktop)."""

    @staticmethod
    def resolve_desktop_dir() -> str:
        """Retourne le chemin vers le répertoire Bureau de l'utilisateur."""
        desktop_dir: str = os.path.join(os.path.expanduser("~"), "Desktop")
        if not os.path.isdir(desktop_dir):
            desktop_dir = os.path.join(os.path.expanduser("~"), "Bureau")
        os.makedirs(desktop_dir, exist_ok=True)
        return desktop_dir

    @staticmethod
    def prepare_cache_busted_ico(
        assets_dir: str, ico_path: str, prefix: str = "app_icon_"
    ) -> str:
        """Copie le .ico sous un nom SHA-256 pour contourner le cache Windows."""
        with open(ico_path, "rb") as f_in:
            digest: str = hashlib.sha256(f_in.read()).hexdigest()[:8]
        for fn in os.listdir(assets_dir):
            if fn.startswith(prefix) and fn.endswith(".ico"):
                try:
                    os.remove(os.path.join(assets_dir, fn))
                except OSError:
                    pass
        busted_ico: str = os.path.join(assets_dir, f"{prefix}{digest}.ico")
        shutil.copy2(ico_path, busted_ico)
        return busted_ico

    @classmethod
    def create_windows_shortcut(
        cls,
        desktop_dir: str,
        shortcut_name: str,
        target_path: str,
        working_dir: str,
        ico_path: str,
        description: str = "",
        ico_prefix: str = "app_icon_",
    ) -> str:
        """Crée le raccourci bureau Windows .lnk pointant vers target_path."""
        lnk_path: str = os.path.join(desktop_dir, f"{shortcut_name}.lnk")
        if os.path.isfile(lnk_path):
            try:
                os.remove(lnk_path)
            except OSError:
                pass
        assets_dir: str = os.path.dirname(os.path.abspath(ico_path))
        unique_ico: str = cls.prepare_cache_busted_ico(
            assets_dir, ico_path, prefix=ico_prefix
        )
        desc_val: str = description or shortcut_name
        ps_cmd: str = (
            "$ws = New-Object -ComObject WScript.Shell; "
            f"$s = $ws.CreateShortcut('{lnk_path}'); "
            f"$s.TargetPath = '{target_path}'; "
            f"$s.WorkingDirectory = '{working_dir}'; "
            f"$s.IconLocation = '{unique_ico},0'; "
            f"$s.Description = '{desc_val}'; "
            "$s.Save()"
        )
        subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=True)
        subprocess.run(["ie4uinit.exe", "-show"], check=False)
        return lnk_path

    @staticmethod
    def create_linux_desktop_entry(
        desktop_dir: str,
        desktop_slug: str,
        app_name: str,
        exec_path: str,
        working_dir: str,
        png_path: str,
        comment: str = "",
    ) -> str:
        """Crée le lanceur bureau Linux .desktop avec son icône PNG."""
        if os.path.isfile(exec_path):
            st = os.stat(exec_path)
            os.chmod(exec_path, st.st_mode | stat.S_IXUSR | stat.S_IXGRP)
        content: str = (
            "[Desktop Entry]\n"
            "Version=1.0\n"
            "Type=Application\n"
            f"Name={app_name}\n"
            f"Comment={comment or app_name}\n"
            f'Exec="{exec_path}"\n'
            f"Path={working_dir}\n"
            f"Icon={png_path}\n"
            "Terminal=false\n"
            "Categories=Utility;Office;\n"
        )
        targets: List[str] = [os.path.join(desktop_dir, f"{desktop_slug}.desktop")]
        apps_dir: str = os.path.expanduser("~/.local/share/applications")
        if os.path.isdir(apps_dir):
            targets.append(os.path.join(apps_dir, f"{desktop_slug}.desktop"))
        for target in targets:
            with open(target, "w", encoding="utf-8") as f_out:
                f_out.write(content)
            os.chmod(target, 0o755)
        return next(iter(targets))
