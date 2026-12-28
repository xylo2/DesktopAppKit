# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Composants graphiques réutilisables (infobulles, onglets, boutons, cartes)."""

import tkinter as tk
from typing import Any, List, Optional
from desktop_app_kit import theme as _theme
from desktop_app_kit.button_widgets import (
    CleanSegmentedTabs,
    create_raw_button,
    set_button_enabled_style,
)
from desktop_app_kit.entry_widget import LabeledModernEntry
from desktop_app_kit.theme import (
    BUTTON_STYLES,
    HAS_CTK,
    UI_COLORS,
    ctk,
    make_widget_keyboard_accessible,
    register_scalable_font,
    scaled_size,
)

__all__ = [
    "AccessibleTooltip",
    "CleanSegmentedTabs",
    "make_styled_button",
    "set_button_enabled_style",
    "make_stat_tile",
    "make_modern_entry",
    "make_card",
]

_REGISTERED_TOOLTIPS: List[Any] = []


class AccessibleTooltip:
    """Infobulle accessible au survol souris ou à la prise de focus clavier."""

    def __init__(self, widget: Any, text: str) -> None:
        """Initialise l'infobulle sur un widget donné."""
        self.widget = widget
        self.text = text
        self.tip_window: Optional[tk.Toplevel] = None
        _REGISTERED_TOOLTIPS.append(self)
        bindings = (
            ("<Enter>", self.show),
            ("<Leave>", self.hide),
            ("<FocusIn>", self.show),
            ("<FocusOut>", self.hide),
        )
        for seq, fn in bindings:
            widget.bind(seq, fn, add="+")

    def show(self, _event: object = None) -> None:
        """Affiche la fenêtre d'infobulle à côté du widget."""
        if self.tip_window is not None or not self.text:
            return
        try:
            tw = tk.Toplevel(self.widget)
            tw.wm_overrideredirect(True)
            pos_x: int = self.widget.winfo_rootx() + 12
            pos_y: int = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
            tw.wm_geometry(f"+{pos_x}+{pos_y}")
            lbl = tk.Label(
                tw,
                text=self.text,
                bg="#0f172a",
                fg="#ffffff",
                font=("Segoe UI", scaled_size(9)),
                padx=10,
                pady=5,
                wraplength=340,
                justify="left",
            )
            lbl.pack()
            self.tip_window = tw
        except tk.TclError:
            self.tip_window = None

    def hide(self, _event: object = None) -> None:
        """Détruit l'infobulle affichée."""
        if self.tip_window is not None:
            try:
                self.tip_window.destroy()
            except tk.TclError:
                pass
            self.tip_window = None


def make_styled_button(
    parent: tk.Misc,
    text: str,
    command: Any,
    variant: str = "primary",
    tooltip: str = "",
    height: int = 34,
) -> Any:
    """Crée un bouton moderne épuré aux dimensions et polices harmonisées."""
    style_tuple = BUTTON_STYLES.get(variant, BUTTON_STYLES["secondary"])
    w_str: str = "bold" if variant in {"primary", "success", "danger"} else "normal"
    base_pt: int = 10 if height >= 36 else 9
    btn = create_raw_button(parent, text, command, style_tuple, base_pt, w_str, height)
    if tooltip:
        AccessibleTooltip(btn, tooltip)
    return btn


def make_stat_tile(
    parent: tk.Misc, value_var: tk.StringVar, label: str, accent: str, bg_tint: str
) -> tk.Frame:
    """Crée une tuile de compteur statistique compacte et adaptative."""
    tile = tk.Frame(
        parent,
        bg=bg_tint,
        highlightbackground=accent,
        highlightthickness=1,
        padx=8,
        pady=7,
    )
    lbl_v = tk.Label(
        tile,
        textvariable=value_var,
        bg=bg_tint,
        fg=accent,
        font=("Segoe UI", scaled_size(14), "bold"),
    )
    lbl_v.pack(anchor="w")
    register_scalable_font(lbl_v, "Segoe UI", 14, "bold")
    lbl_t = tk.Label(
        tile,
        text=label,
        bg=bg_tint,
        fg=UI_COLORS["text"],
        font=("Segoe UI", scaled_size(8), "bold"),
        justify="left",
        anchor="w",
        wraplength=135,
    )
    lbl_t.pack(anchor="w", fill="x", pady=(1, 0))
    register_scalable_font(lbl_t, "Segoe UI", 8, "bold")
    tile.bind(
        "<Configure>",
        lambda e, lbl=lbl_t: (
            lbl.configure(wraplength=max(80, e.width - 16))
            if getattr(e, "width", 0) > 40
            else None
        ),
        add="+",
    )
    return tile


def make_modern_entry(
    parent: tk.Misc,
    textvariable: Optional[tk.StringVar] = None,
    width: int = 240,
    placeholder: str = "",
) -> Any:
    """Crée un champ de saisie moderne avec libellé, aide et bouton d'effacement."""
    helpers = {
        "scaled": scaled_size,
        "reg_font": register_scalable_font,
        "kbd": make_widget_keyboard_accessible,
        "tooltip": AccessibleTooltip,
    }
    return LabeledModernEntry(
        parent=parent,
        textvariable=textvariable,
        width=width,
        placeholder=placeholder,
        colors=UI_COLORS,
        helpers=helpers,
    )


def _on_card_body_configure(event: Any, labels: List[tk.Label]) -> None:
    """Adapte le retour à la ligne des en-têtes lors du redimensionnement."""
    width = getattr(event, "width", 0)
    if width <= 80:
        return
    new_wrap = max(260, width - 32)
    for lbl in labels:
        lbl.configure(wraplength=new_wrap)


def _add_card_label(
    body: tk.Frame, text: str, fg: str, pt: int, weight: str, pady: tuple[int, int]
) -> tk.Label:
    """Crée et empaquette un libellé d'en-tête de carte."""
    lbl = tk.Label(
        body,
        text=text,
        bg=UI_COLORS["card"],
        fg=fg,
        font=("Segoe UI", scaled_size(pt), weight),
        justify="left",
        anchor="w",
        wraplength=520,
    )
    lbl.pack(anchor="w", fill="x", pady=pady)
    register_scalable_font(lbl, "Segoe UI", pt, weight)
    return lbl


def _populate_card_header(body: tk.Frame, title: str, subtitle: str) -> None:
    """Ajoute titre, sous-titre et adaptation dynamique du retour à la ligne."""
    wrapped: List[tk.Label] = []
    if title:
        wrapped.append(
            _add_card_label(body, title, UI_COLORS["text"], 11, "bold", (0, 0))
        )
    if subtitle:
        wrapped.append(
            _add_card_label(body, subtitle, UI_COLORS["muted"], 9, "normal", (2, 6))
        )
    if wrapped:
        body.bind(
            "<Configure>",
            lambda e, lbls=wrapped: _on_card_body_configure(e, lbls),
            add="+",
        )


def make_card(
    parent: tk.Misc, title: str = "", subtitle: str = "", accent_color: str = ""
) -> tk.Frame:
    """Crée une carte avec retour à la ligne dynamique sans largeur forcée."""
    if HAS_CTK and ctk is not None and not _theme.SCREEN_READER_MODE:
        outer = ctk.CTkFrame(
            parent,
            fg_color=UI_COLORS["card"],
            border_width=1,
            border_color=UI_COLORS["border"],
            corner_radius=12,
        )
        outer.pack(fill="x", pady=(0, 8))
        if accent_color:
            bar = ctk.CTkFrame(outer, fg_color=accent_color, width=5, corner_radius=3)
            bar.pack(side="left", fill="y", padx=(4, 0), pady=6)
        body = tk.Frame(outer, bg=UI_COLORS["card"], padx=14, pady=10)
        body.pack(side="left", fill="both", expand=True)
    else:
        outer_tk = tk.Frame(
            parent,
            bg=UI_COLORS["card"],
            highlightbackground=UI_COLORS["border"],
            highlightthickness=1,
        )
        outer_tk.pack(fill="x", pady=(0, 8))
        if accent_color:
            tk.Frame(outer_tk, bg=accent_color, width=5).pack(side="left", fill="y")
        body = tk.Frame(outer_tk, bg=UI_COLORS["card"], padx=14, pady=10)
        body.pack(side="left", fill="both", expand=True)
    _populate_card_header(body, title, subtitle)
    return body
