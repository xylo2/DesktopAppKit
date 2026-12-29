# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Persistance JSON et calcul de largeur optimale pour les colonnes Treeview."""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Any, Dict
from desktop_app_kit.prefs_store import read_ui_prefs, update_ui_prefs


def read_tree_prefs(prefs_path: str) -> Dict[str, Any]:
    """Lit le fichier JSON de préférences UI."""
    return read_ui_prefs(prefs_path)


def write_tree_prefs(prefs_path: str, payload: Dict[str, Any]) -> None:
    """Met à jour atomiquement les préférences UI sur disque."""
    update_ui_prefs(prefs_path, payload)


def compute_fitted_column_width(tree: ttk.Treeview, col_id: str, col_idx: int) -> int:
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
                (body_f.measure(cell_txt) + 28) if body_f else (len(cell_txt) * 8 + 28)
            )
            max_px = max(max_px, cell_px)
    return max(55, min(1200, max_px))
