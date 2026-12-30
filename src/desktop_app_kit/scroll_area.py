# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Conteneur principal épousant la fenêtre et masquant les ascenseurs inutiles."""

import tkinter as tk
from tkinter import ttk
from typing import Any, Optional


class ScrollablePageContainer(tk.Frame):
    """Conteneur défilant verticalement et horizontalement à la demande."""

    def __init__(
        self, parent: tk.Misc, bg_color: str, pad_x: int = 16, pad_y: int = 8
    ) -> None:
        """Initialise le canevas et les ascenseurs adaptatifs."""
        super().__init__(parent, bg=bg_color)
        self._bg: str = bg_color
        self._sync_after_id: Optional[str] = None
        self.canvas = tk.Canvas(
            self,
            bg=bg_color,
            highlightthickness=0,
            bd=0,
        )
        self.v_scroll = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview
        )
        self.h_scroll = ttk.Scrollbar(
            self, orient="horizontal", command=self.canvas.xview
        )
        self.canvas.configure(
            yscrollcommand=self.v_scroll.set,
            xscrollcommand=self.h_scroll.set,
        )
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.canvas.grid(row=0, column=0, sticky="nsew")

        self.inner = tk.Frame(self.canvas, bg=bg_color, padx=pad_x, pady=pad_y)
        self._win_id: int = self.canvas.create_window(
            (0, 0), window=self.inner, anchor="nw"
        )
        self.inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Shift-MouseWheel>", self._on_shift_wheel)
        self.inner.bind("<Shift-MouseWheel>", self._on_shift_wheel)
        self.bind("<Destroy>", self._on_destroy, add="+")

    def _on_destroy(self, event: Any = None) -> None:
        """Annule la synchronisation différée lors de la destruction du conteneur."""
        if event is not None and getattr(event, "widget", None) is not self:
            return
        after_id: Optional[str] = self._sync_after_id
        self._sync_after_id = None
        if after_id is not None:
            try:
                self.after_cancel(after_id)
            except tk.TclError:
                pass

    def _schedule_sync(self) -> None:
        """Regroupe les recalculs de géométrie sur la boucle Tkinter."""
        if self._sync_after_id is not None:
            return
        try:
            self._sync_after_id = self.after_idle(self._sync_scroll_region)
        except tk.TclError:
            self._sync_scroll_region()

    def _sync_scroll_region(self) -> None:
        """Aligne la largeur interne sur le canevas et masque les barres inutiles."""
        self._sync_after_id = None
        try:
            if not self.winfo_exists() or not self.canvas.winfo_exists():
                return
            cw: int = self.canvas.winfo_width()
            ch: int = self.canvas.winfo_height()
            req_w: int = self.inner.winfo_reqwidth()
            req_h: int = self.inner.winfo_reqheight()
            target_w: int = max(cw, req_w) if cw > 1 else req_w
            target_h: int = max(ch, req_h) if ch > 1 else req_h
            self.canvas.itemconfigure(self._win_id, width=target_w, height=target_h)
            need_v: bool = ch > 1 and req_h > (ch + 2)
            if need_v:
                self.v_scroll.grid(row=0, column=1, sticky="ns")
            else:
                self.v_scroll.grid_remove()
                self.canvas.yview_moveto(0.0)
            need_h: bool = cw > 1 and req_w > (cw + 2)
            if need_h:
                self.h_scroll.grid(row=1, column=0, sticky="ew")
            else:
                self.h_scroll.grid_remove()
                self.canvas.xview_moveto(0.0)
            self.canvas.configure(scrollregion=(0, 0, target_w, target_h))
        except tk.TclError:
            return

    def _on_inner_configure(self, _event: Any = None) -> None:
        """Synchronise lors du redimensionnement du contenu."""
        self._schedule_sync()

    def _on_canvas_configure(self, _event: Any = None) -> None:
        """Synchronise lors du redimensionnement de la fenêtre."""
        self._schedule_sync()

    def _on_shift_wheel(self, event: Any) -> str:
        """Gère le défilement horizontal avec Maj + Molette si actif."""
        if not self.h_scroll.winfo_ismapped():
            return "break"
        delta: int = -1 if getattr(event, "delta", 0) > 0 else 1
        self.canvas.xview_scroll(delta * 3, "units")
        return "break"

    def reset_scroll(self) -> None:
        """Remet le défilement en haut à gauche."""
        self._sync_scroll_region()
        try:
            self.canvas.xview_moveto(0.0)
            self.canvas.yview_moveto(0.0)
        except tk.TclError:
            pass
