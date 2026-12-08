# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Barre d'outils compacte de gestion des colonnes au-dessus des tableaux."""

import tkinter as tk
from tkinter import ttk
from typing import Any, List
from desktop_app_kit.theme import register_scalable_font, scaled_size


def _place_toolbar_bar(parent: tk.Misc, bar: tk.Frame) -> None:
    """Insère la barre d'outils en haut du conteneur sans conflit pack/grid."""
    existing_grid: List[tk.Misc] = list(parent.grid_slaves())
    existing_pack: List[tk.Misc] = list(parent.pack_slaves())
    if existing_grid:
        for child in existing_grid:
            child.grid_configure(row=int(child.grid_info().get("row", 0)) + 1)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew")
    elif existing_pack:
        bar.pack(side="top", fill="x", before=next(iter(existing_pack)))
    else:
        bar.pack(side="top", fill="x")


def _populate_toolbar_widgets(
    tree: ttk.Treeview, bar: tk.Frame, mgr: Any
) -> None:
    """Crée les boutons Colonnes/Réinitialiser et le libellé adaptatif."""
    btn_reset = tk.Button(
        bar, text="Réinitialiser", relief="flat", bd=0, bg="#e2e8f0",
        fg="#0f172a", padx=8, pady=2, cursor="hand2", font=("Segoe UI", scaled_size(8)),
        command=mgr.reset_to_default,
    )
    register_scalable_font(btn_reset, "Segoe UI", 8, "normal")
    btn_reset.pack(side="right")
    btn_cols = tk.Button(
        bar, text="Colonnes ▾", relief="flat", bd=0, bg="#e2e8f0",
        fg="#0f172a", padx=8, pady=2, cursor="hand2", font=("Segoe UI", scaled_size(8), "bold"),
    )
    register_scalable_font(btn_cols, "Segoe UI", 8, "bold")
    btn_cols.configure(
        command=lambda b=btn_cols: mgr.open_columns_menu(
            b.winfo_rootx(), b.winfo_rooty() + b.winfo_height()
        )
    )
    btn_cols.pack(side="right", padx=(0, 6))
    lbl_hint = tk.Label(
        bar, text="Glissez les en-têtes pour réordonner • Double-clic pour ajuster",
        bg="#f8fafc", fg="#64748b", font=("Segoe UI", scaled_size(8)), anchor="w", justify="left",
    )
    register_scalable_font(lbl_hint, "Segoe UI", 8, "normal")
    lbl_hint.pack(side="left", fill="x", expand=True, padx=(0, 8))
    bar.bind(
        "<Configure>",
        lambda e, l=lbl_hint: l.configure(wraplength=max(140, e.width - 210)) if getattr(e, "width", 0) > 160 else None,
        add="+",
    )
    setattr(tree, "_col_reset_btn", btn_reset)
    setattr(tree, "_col_menu_btn", btn_cols)


def inject_tree_column_toolbar(tree: ttk.Treeview, mgr: Any) -> None:
    """Injecte la barre d'outils de gestion des colonnes au-dessus d'un Treeview."""
    parent = tree.master
    if parent is None or getattr(parent, "_has_col_toolbar", False):
        return
    setattr(parent, "_has_col_toolbar", True)
    bar = tk.Frame(parent, bg="#f8fafc", padx=6, pady=3)
    _place_toolbar_bar(parent, bar)
    _populate_toolbar_widgets(tree, bar, mgr)
