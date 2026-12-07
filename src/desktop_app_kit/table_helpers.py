# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Cases à cocher, sélection glissée et menus contextuels génériques Treeview."""

import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, List, Optional, Tuple
from desktop_app_kit.theme import scaled_size
from desktop_app_kit.tree_columns import TreeviewColumnLayoutManager
from desktop_app_kit.tree_selection import install_selection_checkboxes


def _popup_context_menu(
    tree: ttk.Treeview,
    items: List[Optional[Tuple[str, Callable[[], Any]]]],
    x_root: int,
    y_root: int,
) -> None:
    """Construit et affiche le menu contextuel tk.Menu avec police adaptée."""
    menu = tk.Menu(tree, tearoff=0, font=("Segoe UI", scaled_size(9)))
    for entry in items:
        if entry is None:
            menu.add_separator()
        else:
            lbl, cb = entry
            menu.add_command(label=lbl, command=cb)
    setattr(tree, "_active_row_menu", menu)
    try:
        menu.tk_popup(x_root, y_root)
    except tk.TclError:
        pass


class TreeviewTableHelper:
    """Fournit cases à cocher, sélection glissée et menus contextuels Treeview."""

    @staticmethod
    def enable_selection_checkboxes(tree: ttk.Treeview) -> None:
        """Ajoute la colonne compacte de cases ☐/☑ et la sélection Espace+Flèches."""
        install_selection_checkboxes(tree)

    @staticmethod
    def bind_row_context_menu(
        tree: ttk.Treeview,
        actions_builder: Callable[[Tuple[str, ...]], List[Optional[Tuple[str, Callable[[], Any]]]]],
    ) -> None:
        """Associe un menu contextuel clic droit (<Button-3>) sur les lignes du tableau."""

        def _on_right_click(event: Any) -> Optional[str]:
            """Ouvre le menu contextuel des actions disponibles sur la sélection."""
            if tree.identify_region(event.x, event.y) == "heading":
                return None
            row_id: str = tree.identify_row(event.y)
            if not row_id:
                return None
            current_sel: Tuple[str, ...] = tuple(tree.selection())
            if row_id not in current_sel:
                tree.selection_set((row_id,))
                tree.focus(row_id)
                current_sel = (row_id,)
            if (items := actions_builder(current_sel)):
                _popup_context_menu(tree, items, int(event.x_root), int(event.y_root))
            return "break"

        tree.bind("<Button-3>", _on_right_click, add="+")

    @staticmethod
    def bind_trackpad_safe_toggle(
        tree: ttk.Treeview, on_toggle_row: Callable[[str], None]
    ) -> None:
        """Active les cases à cocher et bascule le statut uniquement au double-clic."""
        TreeviewColumnLayoutManager.install_global_hook()
        TreeviewColumnLayoutManager.attach_to_tree(tree)
        TreeviewTableHelper.enable_selection_checkboxes(tree)

        def _on_double_click(event: Any) -> Optional[str]:
            """Bascule le statut de la ligne au double-clic gauche."""
            if tree.identify_region(event.x, event.y) in {"heading", "separator"}:
                return None
            if tree.identify_column(event.x) == "#0":
                return None
            if (row_id := tree.identify_row(event.y)):
                on_toggle_row(row_id)
                return "break"
            return None

        tree.bind("<Double-Button-1>", _on_double_click, add="+")
