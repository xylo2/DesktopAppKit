# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Cases à cocher de sélection (#0) et sélection étendue clavier pour Treeview."""

import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, List, Optional, Tuple
from desktop_app_kit.theme import checkbox_col_width, register_checkbox_tree


class _TreeviewSelectionController:
    """Gère les cases #0 (☐/☑) et la sélection glissée Maj/Espace+Flèches."""

    def __init__(self, tree: ttk.Treeview) -> None:
        """Initialise l'état de sélection et configure la colonne #0."""
        self.tree: ttk.Treeview = tree
        self.drag_state: Dict[str, Any] = {
            "space_down": False,
            "anchor": "",
            "shift_anchor": "",
            "base_sel": (),
            "moved": False,
            "on_space_press": self._on_space_press,
            "on_space_release": self._on_space_release,
            "on_shift_nav": self._on_shift_nav,
            "apply_range": self._apply_range,
        }
        setattr(tree, "_space_drag_state", self.drag_state)

    def sync_checks(self, _event: Any = None) -> None:
        """Met à jour les symboles ☐ et ☑ selon la sélection active."""
        try:
            if not self.tree.winfo_exists():
                return
            sel_set = set(self.tree.selection())
            children = self.tree.get_children()
            for iid in children:
                self.tree.item(iid, text="☑" if iid in sel_set else "☐")
            all_checked: bool = bool(children) and len(sel_set) >= len(children)
            self.tree.heading("#0", text="☑" if all_checked else "☐")
        except tk.TclError:
            pass

    def toggle_all_checks(self) -> None:
        """Coche ou décoche toutes les lignes affichées au clic sur l'en-tête."""
        children = self.tree.get_children()
        if not children:
            return
        if len(self.tree.selection()) >= len(children):
            self.tree.selection_remove(children)
        else:
            self.tree.selection_set(children)
        self.sync_checks()

    def _on_space_press(self, _event: Any = None) -> Optional[str]:
        """Enregistre l'ancre au début du maintien de la touche Espace."""
        if self.drag_state["space_down"]:
            return "break"
        self.drag_state["space_down"] = True
        self.drag_state["moved"] = False
        cur_sel: Tuple[str, ...] = tuple(self.tree.selection())
        cur_focus: str = self.tree.focus() or next(iter(cur_sel), "")
        self.drag_state["anchor"] = cur_focus
        self.drag_state["base_sel"] = tuple(x for x in cur_sel if x != cur_focus)
        return None

    def _on_space_release(self, _event: Any = None) -> Optional[str]:
        """Libère le mode glisser-déposer clavier au relâchement d'Espace."""
        was_moved: bool = bool(self.drag_state["moved"])
        self.drag_state["space_down"] = False
        self.drag_state["moved"] = False
        return "break" if was_moved else None

    def _apply_range(self) -> None:
        """Calcule et applique la plage sélectionnée après mouvement du focus."""
        if not self.drag_state["space_down"]:
            return
        children: Tuple[str, ...] = tuple(self.tree.get_children())
        cur_focus: str = self.tree.focus()
        if cur_focus not in children:
            return
        anchor: str = str(self.drag_state["anchor"] or cur_focus)
        if anchor not in children:
            anchor = cur_focus
            self.drag_state["anchor"] = anchor
        lo, hi = sorted((children.index(anchor), children.index(cur_focus)))
        merged: List[str] = list(self.drag_state["base_sel"])
        merged.extend(children[lo : hi + 1])
        self.tree.selection_set(tuple(dict.fromkeys(merged)))
        self.drag_state["moved"] = True
        self.sync_checks()

    def _on_shift_nav(self, event: Any) -> Optional[str]:
        """Étend la sélection avec Maj + Flèches / Page / Début / Fin."""
        children: Tuple[str, ...] = tuple(self.tree.get_children())
        if not children:
            return "break"
        cur_sel: Tuple[str, ...] = tuple(self.tree.selection())
        cur_focus: str = self.tree.focus() or next(iter(cur_sel), children[0])
        if cur_focus not in children:
            cur_focus = children[0]
        anchor: str = str(self.drag_state.get("shift_anchor") or "")
        if anchor not in children or anchor not in cur_sel:
            anchor = cur_focus
            self.drag_state["shift_anchor"] = anchor
        cur_idx: int = children.index(cur_focus)
        sym: str = str(getattr(event, "keysym", "") or "")
        step_map: Dict[str, int] = {
            "Up": cur_idx - 1,
            "Down": cur_idx + 1,
            "Prior": cur_idx - 10,
            "Next": cur_idx + 10,
            "Home": 0,
            "End": len(children) - 1,
        }
        target_idx: int = max(0, min(len(children) - 1, step_map.get(sym, cur_idx)))
        target_id: str = children[target_idx]
        lo, hi = sorted((children.index(anchor), target_idx))
        self.tree.focus(target_id)
        self.tree.see(target_id)
        self.tree.selection_set(children[lo : hi + 1])
        self.sync_checks()
        return "break"

    def _on_left_press(self, event: Any) -> Optional[str]:
        """Gère le clic sur #0 ou mémorise l'ancre de sélection."""
        if self.tree.identify_region(event.x, event.y) == "heading":
            return None
        row_id: str = self.tree.identify_row(event.y)
        if row_id and not (int(getattr(event, "state", 0)) & 0x0001):
            self.drag_state["shift_anchor"] = row_id
        if row_id and self.drag_state["space_down"]:
            keep_prev: bool = bool(getattr(event, "state", 0) & 0x0004)
            self.drag_state["anchor"] = row_id
            self.drag_state["moved"] = True
            self.drag_state["base_sel"] = (
                tuple(x for x in self.tree.selection() if x != row_id)
                if keep_prev
                else ()
            )
            self.tree.focus(row_id)
            if keep_prev:
                self.tree.selection_add((row_id,))
            else:
                self.tree.selection_set((row_id,))
            self.sync_checks()
            return "break"
        if self.tree.identify_column(event.x) == "#0" and row_id:
            self.tree.selection_toggle((row_id,))
            self.sync_checks()
            return "break"
        return None

    def _on_nav_key(self, _event: Any = None) -> None:
        """
        Étend la plage sélectionnée si Espace est maintenu, sinon réinitialise l'ancre.
        """
        if self.drag_state["space_down"]:
            self.tree.after_idle(self._apply_range)
        else:
            self.tree.after_idle(
                lambda: self.drag_state.update({"shift_anchor": self.tree.focus()})
            )

    def attach(self) -> None:
        """Configure la colonne #0 et attache les raccourcis clavier/souris."""
        cb_w: int = checkbox_col_width()
        self.tree.configure(show="tree headings")
        self.tree.heading(
            "#0", text="☐", anchor="center", command=self.toggle_all_checks
        )
        self.tree.column(
            "#0", width=cb_w, minwidth=cb_w, anchor="center", stretch=False
        )
        register_checkbox_tree(self.tree)
        orig_insert = self.tree.insert

        def _wrapped_insert(*args: Any, **kwargs: Any) -> Any:
            """Initialise la case ☐ sur chaque nouvelle ligne insérée."""
            kwargs.setdefault("text", "☐")
            res = orig_insert(*args, **kwargs)
            try:
                self.tree.heading("#0", text="☐")
            except tk.TclError:
                pass
            return res

        self.tree.insert = _wrapped_insert  # type: ignore[method-assign]
        self.tree.bind("<<TreeviewSelect>>", self.sync_checks, add="+")
        self.tree.bind("<ButtonPress-1>", self._on_left_press, add="+")
        self.tree.bind("<KeyPress-space>", self._on_space_press, add="+")
        self.tree.bind("<KeyRelease-space>", self._on_space_release, add="+")
        for seq in ("<Up>", "<Down>", "<Prior>", "<Next>", "<Home>", "<End>"):
            self.tree.bind(seq, self._on_nav_key, add="+")
            self.tree.bind(f"<Shift-{seq[1:]}", self._on_shift_nav, add="+")


def install_selection_checkboxes(tree: ttk.Treeview) -> None:
    """Ajoute la colonne compacte ☐/☑ et la sélection Maj/Espace+Flèches."""
    if getattr(tree, "_has_sel_checkboxes", False):
        return
    setattr(tree, "_has_sel_checkboxes", True)
    try:
        _TreeviewSelectionController(tree).attach()
    except tk.TclError:
        return
