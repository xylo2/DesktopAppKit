# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Gestionnaire de disposition, visibilité et persistance des colonnes Treeview."""

import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, List, Optional, Set, Tuple
from desktop_app_kit.theme import scaled_size
from desktop_app_kit.tree_prefs import (
    compute_fitted_column_width,
    read_tree_prefs,
    write_tree_prefs,
)
from desktop_app_kit.tree_toolbar import inject_tree_column_toolbar


class TreeviewColumnLayoutManager:
    """Gère l'ordre, la visibilité, l'auto-ajustement et la persistance des colonnes."""

    _MANAGERS: Dict[str, "TreeviewColumnLayoutManager"] = {}
    _HOOK_INSTALLED: bool = False

    def __init__(self, tree: ttk.Treeview, table_id: str, prefs_path: str) -> None:
        """Initialise le gestionnaire de colonnes sur un Treeview."""
        self.tree, self.table_id, self.prefs_path = tree, table_id, prefs_path
        self.all_columns: List[str] = [str(c) for c in tree["columns"]]
        self._visible_columns: List[str] = list(self.all_columns)
        self.default_meta: Dict[str, Tuple[str, int, str]] = {
            cid: (
                str(tree.heading(cid, "text") or cid),
                int(tree.column(cid, "width") or 120),
                str(tree.column(cid, "anchor") or "w"),
            )
            for cid in self.all_columns
        }
        self._locked_widths: Set[str] = set()
        self._drag_col: Optional[str] = None
        self._drag_start_x, self._dragging = 0, False

    def get_visible_columns(self) -> List[str]:
        """Retourne la liste ordonnée des colonnes visibles."""
        return list(self._visible_columns)

    def _set_visible_columns(self, cols: List[str]) -> None:
        """Applique la liste des colonnes visibles sur le widget Treeview."""
        valid: List[str] = [c for c in cols if c in self.all_columns]
        if valid:
            self._visible_columns = valid
            self.tree.configure(displaycolumns=tuple(valid))
    def _sync_column_stretch(self) -> None:
        """Conserve la largeur des colonnes ajustées et adapte l'étirement."""
        visible: List[str] = self.get_visible_columns()
        total_w: int = sum(int(self.tree.column(c, "width") or 100) for c in visible)
        allow_stretch: bool = (
            self.tree.winfo_width() > 40 and total_w <= self.tree.winfo_width()
        )
        for cid in visible:
            self.tree.column(
                cid, stretch=(allow_stretch and cid not in self._locked_widths)
            )

    def save_layout(self) -> None:
        """Persiste l'ordre, la visibilité et les largeurs dans .ui_preferences.json."""
        self._sync_column_stretch()
        prefs: Dict[str, Any] = read_tree_prefs(self.prefs_path)
        layouts = prefs.setdefault("tree_layouts", {})
        if isinstance(layouts, dict):
            layouts[self.table_id] = {
                "visible": self.get_visible_columns(),
                "widths": {
                    c: int(self.tree.column(c, "width") or 100) for c in self.all_columns
                },
                "locked": sorted(self._locked_widths),
            }
            write_tree_prefs(self.prefs_path, prefs)

    def apply_saved_layout(self) -> None:
        """Restaure la disposition enregistrée si disponible."""
        entry = (read_tree_prefs(self.prefs_path).get("tree_layouts") or {}).get(
            self.table_id
        )
        if isinstance(entry, dict):
            if isinstance(entry.get("visible"), list) and (
                valid_vis := [
                    str(c) for c in entry["visible"] if str(c) in self.all_columns
                ]
            ):
                self._set_visible_columns(valid_vis)
            if isinstance(entry.get("locked"), list):
                self._locked_widths = {
                    str(c) for c in entry["locked"] if str(c) in self.all_columns
                }
            if isinstance(entry.get("widths"), dict):
                for cid, w_val in entry["widths"].items():
                    if cid in self.all_columns and isinstance(w_val, int) and w_val >= 35:
                        if w_val != self.default_meta[cid][1]:
                            self._locked_widths.add(cid)
                        self.tree.column(
                            cid, width=w_val, stretch=(cid not in self._locked_widths)
                        )
        self._sync_column_stretch()
    def auto_fit_column(self, col_id: str) -> int:
        """Ajuste automatiquement la largeur d'une colonne au contenu affiché."""
        if col_id not in self.all_columns:
            return 0
        fitted_w: int = compute_fitted_column_width(
            self.tree, col_id, self.all_columns.index(col_id)
        )
        self._locked_widths.add(col_id)
        self.tree.column(col_id, width=fitted_w, stretch=False)
        self.save_layout()
        return fitted_w

    def toggle_column_visibility(self, col_id: str) -> None:
        """Affiche ou masque une colonne tout en gardant au moins une visible."""
        if col_id not in self.all_columns:
            return
        visible: List[str] = self.get_visible_columns()
        if col_id in visible:
            if len(visible) <= 1:
                return
            visible = [c for c in visible if c != col_id]
        else:
            visible.append(col_id)
        self._set_visible_columns(visible)
        self.save_layout()

    def move_column_to_x(self, col_id: str, target_x: int) -> None:
        """Déplace une colonne par glisser-déposer vers la position X cible."""
        visible: List[str] = self.get_visible_columns()
        if col_id not in visible or len(visible) < 2:
            return
        acc_x, target_idx = 0, len(visible)
        for idx, cid in enumerate(visible):
            col_w: int = int(self.tree.column(cid, "width") or 100)
            if target_x < acc_x + (col_w // 2):
                target_idx = idx
                break
            acc_x += col_w
        reordered: List[str] = [c for c in visible if c != col_id]
        reordered.insert(max(0, min(target_idx, len(reordered))), col_id)
        if reordered != visible:
            self._set_visible_columns(reordered)
            self.save_layout()

    def reset_to_default(self) -> None:
        """Réinitialise l'ordre, la visibilité et les largeurs par défaut."""
        self._locked_widths.clear()
        self._set_visible_columns(self.all_columns)
        for cid, (_, def_w, _) in self.default_meta.items():
            self.tree.column(cid, width=def_w, stretch=True)
        self._sync_column_stretch()
        prefs: Dict[str, Any] = read_tree_prefs(self.prefs_path)
        layouts = prefs.get("tree_layouts")
        if isinstance(layouts, dict) and self.table_id in layouts:
            del layouts[self.table_id]
            write_tree_prefs(self.prefs_path, prefs)
    def _col_at_x(self, x_pos: int) -> Optional[str]:
        """Identifie l'identifiant de colonne sous la coordonnée X."""
        ident: str = self.tree.identify_column(x_pos)
        if not ident.startswith("#") or not ident[1:].isdigit():
            return None
        vis_idx: int = int(ident[1:]) - 1
        visible: List[str] = self.get_visible_columns()
        return visible[vis_idx] if 0 <= vis_idx < len(visible) else None

    def open_columns_menu(self, x_root: int, y_root: int) -> None:
        """Ouvre le menu contextuel de sélection et d'ajustement des colonnes."""
        menu = tk.Menu(self.tree, tearoff=0, font=("Segoe UI", scaled_size(9)))
        visible: List[str] = self.get_visible_columns()
        for cid in self.all_columns:
            lbl, _, _ = self.default_meta[cid]
            var = tk.BooleanVar(value=(cid in visible))
            state: str = "disabled" if (cid in visible and len(visible) <= 1) else "normal"
            menu.add_checkbutton(
                label=lbl.strip(" ▲▼"), variable=var, state=state,
                command=lambda c=cid: self.toggle_column_visibility(c),
            )
        menu.add_separator()
        menu.add_command(
            label="Ajuster toutes les colonnes au contenu",
            command=lambda: [self.auto_fit_column(c) for c in self.get_visible_columns()],
        )
        menu.add_command(label="Réinitialiser l'affichage par défaut", command=self.reset_to_default)
        menu.tk_popup(x_root, y_root)

    def _on_header_release(self, ev: Any) -> str | None:
        """Finalise le déplacement ou le redimensionnement d'une colonne."""
        self.tree.configure(cursor="")
        if self._drag_col and self._dragging:
            moved, self._drag_col, self._dragging = self._drag_col, None, False
            self.move_column_to_x(moved, int(ev.x))
            return "break"
        self._drag_col, self._dragging = None, False
        if self.tree.identify_region(ev.x, ev.y) == "separator":
            if (sep_col := self._col_at_x(max(1, int(ev.x) - 4))):
                self._locked_widths.add(sep_col)
            self.tree.after(50, self.save_layout)
        return None

    def _on_header_double_click(self, ev: Any) -> str | None:
        """Ajuste automatiquement la colonne au double-clic sur l'en-tête."""
        region: str = self.tree.identify_region(ev.x, ev.y)
        if region in {"heading", "separator"}:
            if (col_id := self._col_at_x(max(1, int(ev.x) - 4) if region == "separator" else int(ev.x))):
                self.auto_fit_column(col_id)
                return "break"
        return None

    def bind_events(self) -> None:
        """Associe les événements souris sur les en-têtes du tableau."""
        self.tree.bind("<ButtonPress-1>", lambda ev: (setattr(self, "_drag_col", self._col_at_x(ev.x)) or setattr(self, "_drag_start_x", int(ev.x)) or setattr(self, "_dragging", False)) if self.tree.identify_region(ev.x, ev.y) == "heading" else None, add="+")
        self.tree.bind("<B1-Motion>", lambda ev: (setattr(self, "_dragging", True), self.tree.configure(cursor="sb_h_double_arrow")) if (self._drag_col and abs(int(ev.x) - self._drag_start_x) >= 10) else None, add="+")
        self.tree.bind("<ButtonRelease-1>", self._on_header_release, add="+")
        self.tree.bind("<Double-Button-1>", self._on_header_double_click, add="+")
        self.tree.bind("<Button-3>", lambda ev: self.open_columns_menu(int(ev.x_root), int(ev.y_root)) if self.tree.identify_region(ev.x, ev.y) == "heading" else None, add="+")
        self.tree.bind("<Configure>", lambda _e: self._sync_column_stretch(), add="+")

    @classmethod
    def attach_to_tree(cls, tree: ttk.Treeview) -> "TreeviewColumnLayoutManager":
        """Attache le gestionnaire de colonnes et sa barre d'outils à un Treeview."""
        if isinstance((existing := getattr(tree, "_col_layout_mgr", None)), cls):
            return existing
        mgr = cls(tree, "_".join(str(c) for c in tree["columns"]), str(getattr(tree.winfo_toplevel(), "_ui_prefs_file", "") or ""))
        mgr.apply_saved_layout()
        mgr.bind_events()
        setattr(tree, "_col_layout_mgr", mgr)
        cls._MANAGERS[str(tree)] = mgr
        inject_tree_column_toolbar(tree, mgr)
        return mgr

    @classmethod
    def install_global_hook(cls) -> None:
        """Installe un hook global sur tous les Treeview de style Modern.Treeview."""
        if cls._HOOK_INSTALLED or (root := getattr(tk, "_default_root", None)) is None:
            return
        cls._HOOK_INSTALLED = True
        root.bind_class("Treeview", "<Map>", lambda ev: cls.attach_to_tree(ev.widget) if isinstance(getattr(ev, "widget", None), ttk.Treeview) and str(ev.widget.cget("style")) == "Modern.Treeview" else None, add="+")
