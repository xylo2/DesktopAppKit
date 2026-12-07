# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Tests unitaires pour TreeviewTableHelper, colonnes, sélection et pagination."""

import json
import os
import tempfile
import tkinter as tk
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from desktop_app_kit import (
    TreeviewColumnLayoutManager,
    TreeviewTableHelper,
    build_paginated_treeview,
    configure_ttk_styles,
)
from desktop_app_kit.tree_prefs import read_tree_prefs, write_tree_prefs
from desktop_app_kit.tree_selection import _TreeviewSelectionController
from desktop_app_kit.tree_toolbar import _place_toolbar_bar


class TestTreeviewHelpers(unittest.TestCase):
    """Vérifie les cases à cocher, menus contextuels, colonnes et pagination."""

    def setUp(self) -> None:
        """Initialise la fenêtre racine et les styles Modern.Treeview."""
        self.root = tk.Tk()
        self.root.withdraw()
        configure_ttk_styles(self.root)

    def tearDown(self) -> None:
        """Détruit la fenêtre racine."""
        self.root.destroy()
    def test_paginated_treeview_selection_and_columns(self) -> None:
        """Vérifie la construction du tableau paginé, cases #0 et colonnes."""
        with tempfile.TemporaryDirectory() as tmp:
            prefs_file: str = os.path.join(tmp, "prefs.json")
            with open(prefs_file, "w", encoding="utf-8") as f_out:
                json.dump(
                    {"tree_layouts": {"col_a_col_b": {"visible": ["col_a", "col_b"], "widths": {"col_a": 140}, "locked": ["col_a"]}}},
                    f_out,
                )
            setattr(self.root, "_ui_prefs_file", prefs_file)
            toggled: list[str] = []
            tree, info_var, btn_prev, btn_next = build_paginated_treeview(
                self.root,
                columns=("col_a", "col_b"),
                headers=(
                    ("col_a", "COLONNE A", 120, "w", lambda: None),
                    ("col_b", "COLONNE B", 100, "center", lambda: None),
                ),
                on_toggle_row=toggled.append,
                on_space=lambda _e: None,
                on_prev=lambda: None,
                on_next=lambda: None,
            )
            self.assertEqual(info_var.get(), "Page 1 / 1")
            self.assertIsNotNone(btn_prev)
            self.assertIsNotNone(btn_next)
            for idx, val in enumerate(("Alpha", "Beta", "Gamma")):
                tree.insert("", "end", iid=str(idx), values=(val, str(idx * 10)))

            st = getattr(tree, "_space_drag_state")
            tree.focus("0")
            st["on_space_press"]()
            tree.focus("2")
            st["apply_range"]()
            self.assertEqual(set(tree.selection()), {"0", "1", "2"})
            self.assertEqual(st["on_space_release"](), "break")

            mgr = TreeviewColumnLayoutManager.attach_to_tree(tree)
            fitted: int = mgr.auto_fit_column("col_a")
            self.assertGreaterEqual(fitted, 55)
            self.assertEqual(mgr.auto_fit_column("unknown"), 0)
            mgr.move_column_to_x("col_a", 10000)
            mgr._set_visible_columns(["col_b", "col_a"])
            self.assertEqual(mgr.get_visible_columns(), ["col_b", "col_a"])
            mgr.toggle_column_visibility("col_a")
            self.assertEqual(mgr.get_visible_columns(), ["col_b"])
            mgr.toggle_column_visibility("col_b")
            self.assertEqual(mgr.get_visible_columns(), ["col_b"])
            mgr.toggle_column_visibility("col_a")
            self.assertEqual(mgr.get_visible_columns(), ["col_b", "col_a"])
            with patch.object(tk.Menu, "tk_popup", new=lambda _self, _x, _y: None):
                mgr.open_columns_menu(10, 10)
            mgr._drag_col, mgr._dragging = "col_b", True
            self.assertEqual(mgr._on_header_release(SimpleNamespace(x=10000, y=5)), "break")
            with patch.multiple(
                tree,
                identify_region=lambda _x, _y: "separator",
                identify_column=lambda _x: "#1",
                identify_row=lambda _y: "0",
            ):
                self.assertIsNone(mgr._on_header_release(SimpleNamespace(x=50, y=5)))
                self.assertEqual(mgr._on_header_double_click(SimpleNamespace(x=50, y=5)), "break")
                tree.event_generate("<ButtonPress-1>", x=50, y=5)
                tree.event_generate("<B1-Motion>", x=80, y=5)
                tree.event_generate("<Button-3>", x=50, y=5)
            mgr.reset_to_default()
            self.assertEqual(mgr.get_visible_columns(), ["col_a", "col_b"])
    def test_selection_controller_and_context_menus(self) -> None:
        """Vérifie le cochage global, clics #0, double-clic, menu et préférences."""
        TreeviewColumnLayoutManager.install_global_hook()
        toggled: list[str] = []
        tree, _, _, _ = build_paginated_treeview(
            self.root,
            columns=("c1",),
            headers=(("c1", "COL 1", 100, "w", lambda: None),),
            on_toggle_row=toggled.append,
            on_space=lambda _e: None,
            on_prev=lambda: None,
            on_next=lambda: None,
        )
        tree.insert("", "end", iid="0", values=("One",))
        tree.insert("", "end", iid="1", values=("Two",))
        ctrl = _TreeviewSelectionController(tree)
        ctrl.toggle_all_checks()
        self.assertEqual(set(tree.selection()), {"0", "1"})
        ctrl.toggle_all_checks()
        self.assertEqual(set(tree.selection()), set())

        ctrl.drag_state["space_down"] = True
        with patch.multiple(
            tree,
            identify_region=lambda _x, _y: "cell",
            identify_row=lambda _y: "0",
            identify_column=lambda _x: "#0",
        ):
            self.assertEqual(ctrl._on_left_press(SimpleNamespace(x=5, y=5, state=0)), "break")
            self.assertEqual(ctrl._on_left_press(SimpleNamespace(x=5, y=5, state=0x0004)), "break")
            ctrl.drag_state["space_down"] = False
            self.assertEqual(ctrl._on_left_press(SimpleNamespace(x=5, y=5, state=0)), "break")

        menu_calls: list[tuple[str, ...]] = []
        TreeviewTableHelper.bind_row_context_menu(
            tree, lambda sel: [(f"Action {len(sel)}", lambda: menu_calls.append(sel))]
        )
        with patch.multiple(
            tree,
            identify_region=lambda _x, _y: "cell",
            identify_row=lambda _y: "1",
            identify_column=lambda _x: "#1",
        ), patch.object(tk.Menu, "tk_popup", new=lambda _self, _x, _y: None):
            tree.event_generate("<Button-3>", x=20, y=20)
            self.assertEqual(tuple(tree.selection()), ("1",))
            tree.event_generate("<Button-1>", x=20, y=20)
            tree.event_generate("<Button-1>", x=20, y=20)

        pack_host = tk.Frame(self.root)
        tk.Label(pack_host, text="Existant").pack()
        _place_toolbar_bar(pack_host, tk.Frame(pack_host))
        empty_host = tk.Frame(self.root)
        _place_toolbar_bar(empty_host, tk.Frame(empty_host))
        self.assertEqual(len(empty_host.pack_slaves()), 1)
        self.assertEqual(read_tree_prefs(""), {})
        write_tree_prefs("", {"a": 1})
