# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Fabriques de boutons modernes et d'onglets pilules harmonisés."""

import tkinter as tk
from typing import Any, Callable, Dict, List, Optional, Tuple
from desktop_app_kit import theme as _theme
from desktop_app_kit.theme import (
    BUTTON_STYLES,
    HAS_CTK,
    UI_COLORS,
    ctk,
    make_widget_keyboard_accessible,
    register_scalable_font,
    scaled_size,
)


def build_tab_pill_button(
    parent: tk.Misc,
    label: str,
    use_ctk: bool,
    tab_h: int,
    on_click: Callable[[], None],
) -> Any:
    """Construit un bouton d'onglet pilule (CTk ou Tkinter)."""
    font_spec = ("Segoe UI", scaled_size(9), "bold")
    if use_ctk and ctk is not None:
        btn: Any = ctk.CTkButton(
            parent,
            text=label,
            height=tab_h,
            corner_radius=8,
            font=font_spec,
            command=on_click,
        )
        setattr(btn, "_base_btn_height", 30)
    else:
        btn = tk.Button(
            parent,
            text=label,
            relief="flat",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            font=font_spec,
            command=on_click,
        )
    register_scalable_font(btn, "Segoe UI", 9, "bold")
    return btn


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
        super().__init__(
            parent,
            bg=UI_COLORS["tab_rail"],
            padx=4,
            pady=3,
            highlightbackground=UI_COLORS["border"],
            highlightthickness=1,
        )
        self.variable = variable
        self.command = command
        self._buttons: Dict[str, Any] = {}
        use_ctk: bool = bool(
            HAS_CTK and ctk is not None and not _theme.SCREEN_READER_MODE
        )
        tab_h: int = max(28, int(round(30 * _theme.UI_FONT_SCALE)))
        for label, value in options:
            btn = build_tab_pill_button(
                self, label, use_ctk, tab_h, lambda v=value: self._select(v)
            )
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
            fg_col: str = (
                UI_COLORS["tab_active_fg"] if active else UI_COLORS["tab_inactive_fg"]
            )
            if HAS_CTK and ctk is not None and isinstance(btn, ctk.CTkButton):
                btn.configure(
                    fg_color=UI_COLORS["tab_active_bg"] if active else "transparent",
                    hover_color=UI_COLORS["primary_hover"] if active else "#e2e8f0",
                    text_color=fg_col,
                )
            else:
                btn.configure(
                    bg=UI_COLORS["tab_active_bg"] if active else UI_COLORS["tab_rail"],
                    fg=fg_col,
                )


def _build_ctk_button(
    parent: tk.Misc,
    text: str,
    command: Callable[[], Any],
    style_tuple: Tuple[str, str, str, int, str],
    font_spec: Tuple[str, int, str],
    height: int,
) -> Any:
    """Construit un bouton CustomTkinter arrondi."""
    bg_c, hov_c, fg_c, bw, bc = style_tuple
    scaled_h: int = max(28, int(round(height * _theme.UI_FONT_SCALE)))
    assert ctk is not None
    btn: Any = ctk.CTkButton(
        parent,
        text=text,
        command=command,
        fg_color=bg_c,
        hover_color=hov_c,
        text_color=fg_c,
        border_width=bw,
        border_color=bc,
        corner_radius=9,
        height=scaled_h,
        font=font_spec,
    )
    setattr(btn, "_base_btn_height", height)
    return btn


def _build_tk_button(
    parent: tk.Misc,
    text: str,
    command: Callable[[], Any],
    style_tuple: Tuple[str, str, str, int, str],
    font_spec: Tuple[str, int, str],
    height: int,
) -> tk.Button:
    """Construit un bouton Tkinter plat moderne."""
    bg_c, hov_c, fg_c, bw, bc = style_tuple
    pad_y: int = 7 if height >= 36 else (4 if height <= 30 else 5)
    tk_bg: str = UI_COLORS["bg"] if bg_c == "transparent" else bg_c
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=tk_bg,
        fg=fg_c,
        activebackground=hov_c,
        activeforeground=fg_c,
        relief="flat",
        bd=0,
        highlightbackground=bc,
        highlightthickness=bw,
        padx=12,
        pady=pad_y,
        cursor="hand2",
        font=font_spec,
    )


def create_raw_button(
    parent: tk.Misc,
    text: str,
    command: Callable[[], Any],
    style_tuple: Tuple[str, str, str, int, str],
    base_pt: int,
    weight: str,
    height: int,
) -> Any:
    """Instancie le widget bouton brut (CTkButton ou tk.Button)."""
    font_spec = ("Segoe UI", scaled_size(base_pt), weight)
    if HAS_CTK and ctk is not None and not _theme.SCREEN_READER_MODE:
        btn = _build_ctk_button(parent, text, command, style_tuple, font_spec, height)
    else:
        btn = _build_tk_button(parent, text, command, style_tuple, font_spec, height)
    register_scalable_font(btn, "Segoe UI", base_pt, weight)
    make_widget_keyboard_accessible(btn, command=command)
    return btn


def set_button_enabled_style(
    btn: Any, enabled: bool, active_variant: str = "primary"
) -> None:
    """Bascule l'état actif/désactivé d'un bouton avec un contraste élevé."""
    style = BUTTON_STYLES.get(active_variant, BUTTON_STYLES["primary"])
    bg_c, hov_c, fg_c, bw, bc = style
    dis_bg, dis_fg, dis_bd = "#cbd5e1", "#334155", "#94a3b8"
    if HAS_CTK and ctk is not None and isinstance(btn, ctk.CTkButton):
        btn.configure(
            state="normal" if enabled else "disabled",
            fg_color=bg_c if enabled else dis_bg,
            hover_color=hov_c if enabled else dis_bg,
            text_color=fg_c if enabled else dis_fg,
            border_width=bw if enabled else 1,
            border_color=bc if enabled else dis_bd,
        )
    else:
        tk_bg = UI_COLORS["bg"] if bg_c == "transparent" else bg_c
        btn.configure(
            state="normal" if enabled else "disabled",
            bg=tk_bg if enabled else dis_bg,
            fg=fg_c if enabled else dis_fg,
            disabledforeground=dis_fg,
        )
