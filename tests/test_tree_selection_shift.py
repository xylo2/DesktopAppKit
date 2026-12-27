# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Tests unitaires de la sélection clavier Maj+Flèches sur Treeview."""

import importlib
import os
import sys
import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace
import unittest

_SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

import desktop_app_kit.tree_selection as _ts_mod

importlib.reload(_ts_mod)


class TestTreeSelectionShift(unittest.TestCase):
    """Vérifie l'extension de sélection au clavier avec Shift+Up/Down."""

    def test_shift_down_and_up_extend_selection(self) -> None:
        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest("Affichage Tkinter indisponible")
            return
        try:
            root.withdraw()
            tree = ttk.Treeview(root, columns=("col1",), selectmode="extended")
            tree.pack()
            _ts_mod.install_selection_checkboxes(tree)
            for idx in range(5):
                tree.insert("", "end", iid=f"r{idx}", values=(f"Ligne {idx}",))
            root.update_idletasks()
            tree.focus("r1")
            tree.selection_set(("r1",))
            ctrl = getattr(tree, "_space_drag_state")
            ctrl["shift_anchor"] = "r1"
            shift_fn = ctrl["on_shift_nav"]
            shift_fn(SimpleNamespace(keysym="Down"))
            self.assertEqual(tuple(tree.selection()), ("r1", "r2"))
            shift_fn(SimpleNamespace(keysym="Down"))
            self.assertEqual(tuple(tree.selection()), ("r1", "r2", "r3"))
            shift_fn(SimpleNamespace(keysym="Up"))
            self.assertEqual(tuple(tree.selection()), ("r1", "r2"))
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
