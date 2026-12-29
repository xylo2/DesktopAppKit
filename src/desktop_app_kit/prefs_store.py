# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Lecture et écriture atomique centralisée du fichier .ui_preferences.json."""

import json
import os
import tempfile
import threading
from typing import Any, Dict

_PREFS_LOCK = threading.Lock()


def read_ui_prefs(prefs_path: str) -> Dict[str, Any]:
    """Lit en sécurité le dictionnaire JSON des préférences d'interface."""
    if not prefs_path or not os.path.isfile(prefs_path):
        return {}
    try:
        with open(prefs_path, "r", encoding="utf-8") as f_in:
            data = json.load(f_in)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def update_ui_prefs(prefs_path: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    """Fusionne atomiquement des clés dans .ui_preferences.json sans écrasement."""
    if not prefs_path:
        return dict(updates)
    abs_path: str = os.path.realpath(prefs_path)
    parent_dir: str = os.path.dirname(abs_path)
    with _PREFS_LOCK:
        merged: Dict[str, Any] = read_ui_prefs(abs_path)
        merged.update(updates)
        try:
            if parent_dir:
                os.makedirs(parent_dir, exist_ok=True)
            fd, tmp_path = tempfile.mkstemp(
                prefix=".ui_prefs_", suffix=".tmp", dir=parent_dir or None
            )
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as f_out:
                    json.dump(merged, f_out, ensure_ascii=False, indent=2)
                os.replace(tmp_path, abs_path)
            except BaseException:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
                raise
        except OSError:
            pass
        return merged
