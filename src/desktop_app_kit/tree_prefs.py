# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Persistance JSON et calcul de largeur optimale pour les colonnes Treeview."""

import json
import os
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Any, Dict


def read_tree_prefs(prefs_path: str) -> Dict[str, Any]:
    """Lit le fichier JSON de préférences UI."""
    if not prefs_path or not os.path.isfile(prefs_path):
        return {}
    try:
        with open(prefs_path, "r", encoding="utf-8") as f_in:
            data = json.load(f_in)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def write_tree_prefs(prefs_path: str, payload: Dict[str, Any]) -> None:
    """Écrit les préférences UI sur disque."""
    if not prefs_path:
        return
    try:
        parent_d: str = os.path.dirname(os.path.abspath(prefs_path))
        if parent_d:
            os.makedirs(parent_d, exist_ok=True)
        with open(prefs_path, "w", encoding="utf-8") as f_out:
            json.dump(payload, f_out, ensure_ascii=False, indent=2)
    except OSError:
        pass
def compute_fitted_column_width(
    tree: ttk.Treeview, col_id: str, col_idx: int
) -> int:
    """Calcule la largeur minimale en pixels pour afficher en-tête et valeurs."""
    try:
        body_f = tkfont.nametofont("TkDefaultFont")
    except tk.TclError:
        body_f = None
    hdr_txt: str = str(tree.heading(col_id, "text") or col_id)
    max_px: int = (body_f.measure(hdr_txt) + 34) if body_f else (len(hdr_txt) * 8 + 34)
    for iid in tree.get_children():
        vals = tree.item(iid, "values")
        if isinstance(vals, (list, tuple)) and col_idx < len(vals):
            cell_txt: str = str(vals[col_idx] or "")
            cell_px: int = (
                (body_f.measure(cell_txt) + 28)
                if body_f
                else (len(cell_txt) * 8 + 28)
            )
            max_px = max(max_px, cell_px)
    return max(55, min(1200, max_px))
