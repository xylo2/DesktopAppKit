# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Composants graphiques réutilisables (infobulles, onglets, boutons, cartes)."""

import tkinter as tk
from typing import Any, Callable, Dict, List, Optional, Tuple
from desktop_app_kit import theme as _theme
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

_REGISTERED_TOOLTIPS: List[Any] = []


class AccessibleTooltip:
    """Infobulle accessible au survol souris ou à la prise de focus clavier."""

    def __init__(self, widget: Any, text: str) -> None:
        """Initialise l'infobulle sur un widget donné."""
        self.widget, self.text, self.tip_window = widget, text, None
        _REGISTERED_TOOLTIPS.append(self)
        for seq, fn in (("<Enter>", self.show), ("<Leave>", self.hide), ("<FocusIn>", self.show), ("<FocusOut>", self.hide)):
            widget.bind(seq, fn, add="+")

    def show(self, _event: object = None) -> None:
        """Affiche la fenêtre d'infobulle à côté du widget."""
        if self.tip_window is not None or not self.text:
            return
        try:
            tw = tk.Toplevel(self.widget)
            tw.wm_overrideredirect(True)
            tw.wm_geometry(f"+{self.widget.winfo_rootx() + 12}+{self.widget.winfo_rooty() + self.widget.winfo_height() + 6}")
            tk.Label(tw, text=self.text, bg="#0f172a", fg="#ffffff", font=("Segoe UI", scaled_size(9)), padx=10, pady=5, wraplength=340, justify="left").pack()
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
class CleanSegmentedTabs(tk.Frame):
    """Sélecteur d'onglets pilules modernes avec compteurs dynamiques."""

    def __init__(
        self,
        parent: Any,
        options: List[Tuple[str, str]],
        variable: tk.StringVar,
        command: Optional[Callable[[str], None]] = None,
    ) -> None:
        """Initialise les onglets segmentés."""
        super().__init__(parent, bg=UI_COLORS["tab_rail"], padx=4, pady=3, highlightbackground=UI_COLORS["border"], highlightthickness=1)
        self.variable, self.command, self._buttons = variable, command, {}
        use_ctk: bool = bool(HAS_CTK and ctk is not None and not _theme.SCREEN_READER_MODE)
        for label, value in options:
            btn = (
                ctk.CTkButton(self, text=label, height=30, corner_radius=8, font=("Segoe UI", scaled_size(9), "bold"), command=lambda v=value: self._select(v))
                if use_ctk
                else tk.Button(self, text=label, relief="flat", bd=0, padx=10, pady=4, cursor="hand2", font=("Segoe UI", scaled_size(9), "bold"), command=lambda v=value: self._select(v))
            )
            register_scalable_font(btn, "Segoe UI", 9, "bold")
            btn.pack(side="left", padx=2)
            self._buttons[value] = btn
        self._refresh()

    def set_option_labels(self, labels_by_value: Dict[str, str]) -> None:
        """Met à jour dynamiquement les libellés des onglets."""
        for val, new_lbl in labels_by_value.items():
            if val in self._buttons:
                try:
                    self._buttons[val].configure(text=new_lbl)
                except tk.TclError:
                    pass

    def _select(self, value: str) -> None:
        """Sélectionne un onglet et notifie le callback."""
        self.variable.set(value)
        self._refresh()
        if self.command is not None:
            self.command(value)

    def _refresh(self) -> None:
        """Actualise le style actif/inactif de chaque onglet."""
        cur: str = self.variable.get()
        for val, btn in self._buttons.items():
            active: bool = val == cur
            if HAS_CTK and ctk is not None and isinstance(btn, ctk.CTkButton):
                btn.configure(fg_color=UI_COLORS["tab_active_bg"] if active else "transparent", hover_color=UI_COLORS["primary_hover"] if active else "#e2e8f0", text_color=UI_COLORS["tab_active_fg"] if active else UI_COLORS["tab_inactive_fg"])
            else:
                btn.configure(bg=UI_COLORS["tab_active_bg"] if active else UI_COLORS["tab_rail"], fg=UI_COLORS["tab_active_fg"] if active else UI_COLORS["tab_inactive_fg"])
def make_styled_button(
    parent: tk.Misc,
    text: str,
    command: Callable[[], Any],
    variant: str = "primary",
    tooltip: str = "",
) -> Any:
    """Crée un bouton moderne épuré (CTk arrondi ou Tkinter plat moderne)."""
    bg_c, hov_c, fg_c, bw, bc = BUTTON_STYLES.get(variant, BUTTON_STYLES["secondary"])
    w_str: str = "bold" if variant in {"primary", "success", "danger"} else "normal"
    if HAS_CTK and ctk is not None and not _theme.SCREEN_READER_MODE:
        btn: Any = ctk.CTkButton(parent, text=text, command=command, fg_color=bg_c, hover_color=hov_c, text_color=fg_c, border_width=bw, border_color=bc, corner_radius=9, height=34, font=("Segoe UI", scaled_size(10), w_str))
        register_scalable_font(btn, "Segoe UI", 10, w_str)
    else:
        btn = tk.Button(parent, text=text, command=command, bg=UI_COLORS["bg"] if bg_c == "transparent" else bg_c, fg=fg_c, activebackground=hov_c, activeforeground=fg_c, relief="flat", bd=0, highlightbackground=bc, highlightthickness=bw, padx=13, pady=6, cursor="hand2", font=("Segoe UI", scaled_size(9), w_str))
        register_scalable_font(btn, "Segoe UI", 9, w_str)
    make_widget_keyboard_accessible(btn, command=command)
    if tooltip:
        AccessibleTooltip(btn, tooltip)
    return btn


def set_button_enabled_style(
    btn: Any, enabled: bool, active_variant: str = "primary"
) -> None:
    """Bascule l'état actif/désactivé d'un bouton avec un contraste élevé."""
    bg_c, hov_c, fg_c, bw, bc = BUTTON_STYLES.get(active_variant, BUTTON_STYLES["primary"])
    disabled_bg, disabled_fg, disabled_border = "#cbd5e1", "#334155", "#94a3b8"
    if HAS_CTK and ctk is not None and isinstance(btn, ctk.CTkButton):
        btn.configure(state="normal" if enabled else "disabled", fg_color=bg_c if enabled else disabled_bg, hover_color=hov_c if enabled else disabled_bg, text_color=fg_c if enabled else disabled_fg, border_width=bw if enabled else 1, border_color=bc if enabled else disabled_border)
    else:
        btn.configure(state="normal" if enabled else "disabled", bg=(UI_COLORS["bg"] if bg_c == "transparent" else bg_c) if enabled else disabled_bg, fg=fg_c if enabled else disabled_fg, disabledforeground=disabled_fg)


def make_stat_tile(
    parent: tk.Misc, value_var: tk.StringVar, label: str, accent: str, bg_tint: str
) -> tk.Frame:
    """Crée une tuile de compteur statistique."""
    tile = tk.Frame(parent, bg=bg_tint, highlightbackground=accent, highlightthickness=1, padx=12, pady=10)
    lbl_v = tk.Label(tile, textvariable=value_var, bg=bg_tint, fg=accent, font=("Segoe UI", scaled_size(18), "bold"))
    lbl_v.pack(anchor="w")
    register_scalable_font(lbl_v, "Segoe UI", 18, "bold")
    lbl_t = tk.Label(tile, text=label, bg=bg_tint, fg=UI_COLORS["text"], font=("Segoe UI", scaled_size(9), "bold"))
    lbl_t.pack(anchor="w", pady=(2, 0))
    register_scalable_font(lbl_t, "Segoe UI", 9, "bold")
    return tile


def make_modern_entry(
    parent: tk.Misc,
    textvariable: Optional[tk.StringVar] = None,
    width: int = 240,
    placeholder: str = "",
) -> Any:
    """Crée un champ de saisie moderne avec libellé, aide et bouton d'effacement."""
    return LabeledModernEntry(
        parent=parent,
        textvariable=textvariable,
        width=width,
        placeholder=placeholder,
        colors=UI_COLORS,
        scaled_fn=scaled_size,
        reg_font_fn=register_scalable_font,
        kbd_fn=make_widget_keyboard_accessible,
        tooltip_cls=AccessibleTooltip,
    )
def _populate_card_header(body: tk.Frame, title: str, subtitle: str) -> None:
    """Ajoute titre, sous-titre et adaptation dynamique du retour à la ligne."""
    wrapped: list[tk.Label] = []
    if title:
        lbl_t = tk.Label(
            body, text=title, bg=UI_COLORS["card"], fg=UI_COLORS["text"],
            font=("Segoe UI", scaled_size(11), "bold"), justify="left", anchor="w", wraplength=520,
        )
        lbl_t.pack(anchor="w", fill="x")
        register_scalable_font(lbl_t, "Segoe UI", 11, "bold")
        wrapped.append(lbl_t)
    if subtitle:
        lbl_s = tk.Label(
            body, text=subtitle, bg=UI_COLORS["card"], fg=UI_COLORS["muted"],
            font=("Segoe UI", scaled_size(9)), justify="left", anchor="w", wraplength=520,
        )
        lbl_s.pack(anchor="w", fill="x", pady=(2, 6))
        register_scalable_font(lbl_s, "Segoe UI", 9, "normal")
        wrapped.append(lbl_s)
    if wrapped:
        body.bind(
            "<Configure>",
            lambda e, lbls=wrapped: [
                lbl.configure(wraplength=max(260, e.width - 32))
                for lbl in lbls if getattr(e, "width", 0) > 80
            ],
            add="+",
        )


def make_card(
    parent: tk.Misc, title: str = "", subtitle: str = "", accent_color: str = ""
) -> tk.Frame:
    """Crée une carte avec retour à la ligne dynamique sans largeur minimale forcée."""
    if HAS_CTK and ctk is not None and not _theme.SCREEN_READER_MODE:
        outer = ctk.CTkFrame(
            parent, fg_color=UI_COLORS["card"], border_width=1,
            border_color=UI_COLORS["border"], corner_radius=12,
        )
        outer.pack(fill="x", pady=(0, 8))
        if accent_color:
            bar = ctk.CTkFrame(outer, fg_color=accent_color, width=5, corner_radius=3)
            bar.pack(side="left", fill="y", padx=(4, 0), pady=6)
        body = tk.Frame(outer, bg=UI_COLORS["card"], padx=14, pady=10)
        body.pack(side="left", fill="both", expand=True)
    else:
        outer_tk = tk.Frame(
            parent, bg=UI_COLORS["card"],
            highlightbackground=UI_COLORS["border"], highlightthickness=1,
        )
        outer_tk.pack(fill="x", pady=(0, 8))
        if accent_color:
            tk.Frame(outer_tk, bg=accent_color, width=5).pack(side="left", fill="y")
        body = tk.Frame(outer_tk, bg=UI_COLORS["card"], padx=14, pady=10)
        body.pack(side="left", fill="both", expand=True)
    _populate_card_header(body, title, subtitle)
    return body
