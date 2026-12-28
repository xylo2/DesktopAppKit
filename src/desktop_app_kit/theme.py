# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Palette de couleurs, facteur de zoom, lecteur d'écran et styles ttk."""

import json
import os
import sys
import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    import customtkinter as ctk  # type: ignore[import-untyped]

    HAS_CTK: bool = True
except ImportError:
    ctk = None
    HAS_CTK = False

UI_COLORS: Dict[str, str] = {
    "bg": "#eef2f6",
    "sidebar": "#0f172a",
    "sidebar_hover": "#1e293b",
    "sidebar_active": "#2563eb",
    "card": "#ffffff",
    "card_alt": "#f8fafc",
    "border": "#cbd5e1",
    "border_strong": "#94a3b8",
    "text": "#0f172a",
    "muted": "#475569",
    "primary": "#2563eb",
    "primary_hover": "#1d4ed8",
    "success": "#059669",
    "success_hover": "#047857",
    "danger": "#dc2626",
    "danger_hover": "#b91c1c",
    "danger_soft_bg": "#fef2f2",
    "danger_soft_hover": "#fee2e2",
    "danger_soft_border": "#fca5a5",
    "danger_soft_fg": "#b91c1c",
    "secondary_bg": "#f1f5f9",
    "secondary_hover": "#e2e8f0",
    "tab_rail": "#e2e8f0",
    "tab_active_bg": "#1e293b",
    "tab_active_fg": "#ffffff",
    "tab_inactive_fg": "#334155",
    "warning_bg": "#fef3c7",
    "warning_fg": "#92400e",
    "log_bg": "#0b1120",
    "log_fg": "#e2e8f0",
}
BUTTON_STYLES: Dict[str, Tuple[str, str, str, int, str]] = {
    "primary": (
        UI_COLORS["primary"],
        UI_COLORS["primary_hover"],
        "#ffffff",
        0,
        UI_COLORS["primary"],
    ),
    "success": (
        UI_COLORS["success"],
        UI_COLORS["success_hover"],
        "#ffffff",
        0,
        UI_COLORS["success"],
    ),
    "danger": (
        UI_COLORS["danger"],
        UI_COLORS["danger_hover"],
        "#ffffff",
        0,
        UI_COLORS["danger"],
    ),
    "danger_soft": (
        UI_COLORS["danger_soft_bg"],
        UI_COLORS["danger_soft_hover"],
        UI_COLORS["danger_soft_fg"],
        1,
        UI_COLORS["danger_soft_border"],
    ),
    "ghost": ("#ffffff", "#f1f5f9", UI_COLORS["muted"], 1, UI_COLORS["border"]),
    "secondary": (
        UI_COLORS["secondary_bg"],
        UI_COLORS["secondary_hover"],
        UI_COLORS["text"],
        1,
        UI_COLORS["border"],
    ),
}
BASE_READABILITY_MULTIPLIER: float = 1.4
UI_FONT_SCALE: float = 1.0
_ENV_SR: str = os.environ.get("ANONYMIZER_SCREEN_READER", "").strip().lower()
SCREEN_READER_MODE: bool = "--screen-reader" in sys.argv or _ENV_SR in {
    "1",
    "true",
    "yes",
}
_SCALED_WIDGETS: List[Tuple[Any, str, int, str]] = []
_SCALED_CHECKBOX_TREES: List[ttk.Treeview] = []
_ACTIVE_TTK_STYLE: Optional[ttk.Style] = None


def set_screen_reader_mode(enabled: bool) -> bool:
    """Active ou désactive le mode lecteur d'écran natif."""
    global SCREEN_READER_MODE
    SCREEN_READER_MODE = bool(enabled)
    return SCREEN_READER_MODE


def effective_font_scale() -> float:
    """Retourne l'échelle réelle incluant le calibrage 100 % confortable."""
    return UI_FONT_SCALE * BASE_READABILITY_MULTIPLIER


def scaled_size(base_pt: int) -> int:
    """Calcule une taille de police mise à l'échelle."""
    return max(9, int(round(base_pt * effective_font_scale())))


def checkbox_col_width() -> int:
    """Calcule la largeur harmonisée de la colonne case à cocher (#0)."""
    return max(34, int(round(34 * effective_font_scale())))


def register_checkbox_tree(tree: ttk.Treeview) -> None:
    """Enregistre un Treeview pour mettre à jour la largeur de #0 au zoom."""
    if tree not in _SCALED_CHECKBOX_TREES:
        _SCALED_CHECKBOX_TREES.append(tree)


def register_scalable_font(
    widget: Any, family: str, base_pt: int, weight: str = "normal"
) -> Tuple[str, int, str]:
    """Enregistre un widget pour le redimensionnement dynamique des polices."""
    _SCALED_WIDGETS.append((widget, family, base_pt, weight))
    return (family, scaled_size(base_pt), weight)


def load_saved_ui_font_scale(prefs_path: str) -> float:
    """Charge le facteur de zoom enregistré dans les préférences UI."""
    global UI_FONT_SCALE
    if prefs_path and os.path.isfile(prefs_path):
        try:
            with open(prefs_path, "r", encoding="utf-8") as f_in:
                payload = json.load(f_in)
            if isinstance(payload, dict) and "font_scale" in payload:
                val: float = round(float(payload["font_scale"]), 2)
                UI_FONT_SCALE = max(0.85, min(1.3, val))
                return UI_FONT_SCALE
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            pass
    return UI_FONT_SCALE


def save_ui_font_scale(prefs_path: str, scale: float) -> None:
    """Enregistre le facteur de zoom dans .ui_preferences.json."""
    if not prefs_path:
        return
    try:
        os.makedirs(os.path.dirname(os.path.abspath(prefs_path)), exist_ok=True)
        existing: Dict[str, Any] = {}
        if os.path.isfile(prefs_path):
            try:
                with open(prefs_path, "r", encoding="utf-8") as f_in:
                    loaded = json.load(f_in)
                if isinstance(loaded, dict):
                    existing = loaded
            except (OSError, json.JSONDecodeError):
                pass
        existing["font_scale"] = max(0.85, min(1.3, round(float(scale), 2)))
        with open(prefs_path, "w", encoding="utf-8") as f_out:
            json.dump(existing, f_out, ensure_ascii=False, indent=2)
    except OSError:
        pass


def _sync_scaled_trees_and_styles() -> None:
    """Met à jour les styles Modern.Treeview et les colonnes #0 au zoom."""
    eff: float = effective_font_scale()
    if _ACTIVE_TTK_STYLE is not None:
        try:
            rh: int = max(28, int(round(28 * eff)))
            _ACTIVE_TTK_STYLE.configure(
                "Modern.Treeview", rowheight=rh, font=("Segoe UI", scaled_size(9))
            )
            _ACTIVE_TTK_STYLE.configure(
                "Modern.Treeview.Heading", font=("Segoe UI", scaled_size(9), "bold")
            )
        except tk.TclError:
            pass
    cb_w: int = checkbox_col_width()
    alive_trees: List[ttk.Treeview] = []
    for tree in _SCALED_CHECKBOX_TREES:
        try:
            if tree.winfo_exists():
                tree.column("#0", width=cb_w, minwidth=cb_w)
                alive_trees.append(tree)
        except tk.TclError:
            pass
    _SCALED_CHECKBOX_TREES[:] = alive_trees


def set_ui_font_scale(new_scale: float, prefs_path: str = "") -> float:
    """Applique un nouveau facteur de zoom à l'ensemble des widgets."""
    global UI_FONT_SCALE
    UI_FONT_SCALE = max(0.85, min(1.3, round(new_scale, 2)))
    eff: float = effective_font_scale()
    alive: List[Tuple[Any, str, int, str]] = []
    for widget, family, base_pt, weight in _SCALED_WIDGETS:
        try:
            if widget.winfo_exists():
                widget.configure(font=(family, scaled_size(base_pt), weight))
                if HAS_CTK and ctk is not None and isinstance(widget, ctk.CTkButton):
                    base_h: int = int(getattr(widget, "_base_btn_height", 34))
                    widget.configure(height=max(28, int(round(base_h * eff))))
                alive.append((widget, family, base_pt, weight))
        except tk.TclError:
            pass
    _SCALED_WIDGETS[:] = alive
    _sync_scaled_trees_and_styles()
    if prefs_path:
        save_ui_font_scale(prefs_path, UI_FONT_SCALE)
    return UI_FONT_SCALE


def make_widget_keyboard_accessible(
    widget: Any, command: Optional[Callable[[], Any]] = None
) -> None:
    """Rend un widget navigable au clavier (Tab, Entrée, Espace)."""
    try:
        widget.configure(takefocus=1)
    except (tk.TclError, ValueError):
        try:
            tk.Widget.configure(widget, takefocus=1)
        except tk.TclError:
            pass
    if command is not None:
        for seq in ("<Return>", "<KP_Enter>", "<space>"):
            widget.bind(seq, lambda _e, cmd=command: (cmd(), "break"), add="+")


def _configure_treeview_style(style: ttk.Style) -> None:
    """Configure l'apparence Modern.Treeview et de ses en-têtes."""
    rh: int = max(28, int(round(28 * effective_font_scale())))
    style.layout("Modern.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    style.configure(
        "Modern.Treeview",
        background="#ffffff",
        fieldbackground="#ffffff",
        foreground=UI_COLORS["text"],
        rowheight=rh,
        font=("Segoe UI", scaled_size(9)),
        borderwidth=0,
        relief="flat",
    )
    style.configure(
        "Modern.Treeview.Heading",
        background="#f8fafc",
        foreground="#334155",
        font=("Segoe UI", scaled_size(9), "bold"),
        relief="flat",
        borderwidth=0,
        padding=(6, 7),
    )
    style.map("Modern.Treeview.Heading", background=[("active", "#eef2ff")])
    style.map(
        "Modern.Treeview",
        background=[("selected", "#dbeafe")],
        foreground=[("selected", "#1e3a8a")],
    )


def configure_ttk_styles(root: tk.Misc) -> None:
    """Configure les styles ttk épurés sans relief 3D."""
    global _ACTIVE_TTK_STYLE
    style = ttk.Style(root)
    _ACTIVE_TTK_STYLE = style
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    _configure_treeview_style(style)
    style.configure(
        "TScrollbar",
        background="#cbd5e1",
        troughcolor="#f8fafc",
        borderwidth=0,
        arrowsize=12,
    )
