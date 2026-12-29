# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Infobulle accessible au survol souris ou à la prise de focus clavier."""

import tkinter as tk
from typing import Any, List, Optional
from desktop_app_kit.theme import scaled_size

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
