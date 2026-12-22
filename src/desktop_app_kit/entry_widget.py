# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Champ de saisie encadré avec texte indicatif et bouton d'effacement."""

import tkinter as tk
from typing import Any, Callable, Optional


def _is_search_placeholder(placeholder: str) -> tuple[str, bool]:
    """Normalise le placeholder et indique s'il s'agit d'un champ recherche."""
    eff_ph: str = (placeholder or "").strip()
    low: str = eff_ph.lower()
    return eff_ph, bool(eff_ph) and ("recherch" in low or "filtrer" in low)


def _create_entry_wrapper(parent: tk.Misc, colors: dict[str, str]) -> tk.Frame:
    """Crée le cadre encadré hébergeant le champ de saisie."""
    return tk.Frame(
        parent,
        bg="#ffffff",
        highlightbackground=colors["border_strong"],
        highlightthickness=1,
        padx=8,
        pady=4,
    )


class LabeledModernEntry(tk.Entry):
    """Champ de saisie encadré avec texte indicatif et bouton effacer."""

    def __init__(
        self,
        parent: tk.Misc,
        textvariable: Optional[tk.StringVar],
        width: int,
        placeholder: str,
        colors: dict[str, str],
        helpers: dict[str, Any],
    ) -> None:
        """Initialise le champ de saisie avec libellé optionnel de recherche."""
        eff_ph, is_search = _is_search_placeholder(placeholder)
        self.wrapper = _create_entry_wrapper(parent, colors)
        self._var: tk.StringVar = textvariable or tk.StringVar()
        scaled_fn: Callable[[int], int] = helpers["scaled"]
        reg_font_fn: Callable[..., Any] = helpers["reg_font"]
        super().__init__(
            self.wrapper,
            textvariable=self._var,
            width=max(14, width // 8),
            relief="flat",
            bd=0,
            bg="#ffffff",
            fg=colors["text"],
            insertbackground=colors["primary"],
            font=("Segoe UI", scaled_fn(10)),
        )
        reg_font_fn(self, "Segoe UI", 10, "normal")
        helpers["kbd"](self)
        self._build_subwidgets(
            eff_ph, is_search, colors, scaled_fn, reg_font_fn, helpers["tooltip"]
        )

    def _clear_input(self) -> None:
        """Vide le champ de saisie et redonne le focus."""
        self._var.set("")
        self.focus_set()
        self.event_generate("<KeyRelease>")

    def _attach_clear_and_bindings(
        self,
        is_search: bool,
        colors: dict[str, str],
        scaled_fn: Callable[[int], int],
        reg_font_fn: Callable[..., Any],
        tooltip_cls: Any,
    ) -> None:
        """Ajoute le bouton effacer, les événements focus et l'infobulle."""
        self._btn_clear = tk.Button(
            self.wrapper,
            text="✕",
            relief="flat",
            bd=0,
            bg="#ffffff",
            fg="#64748b",
            activebackground="#f1f5f9",
            activeforeground=colors["text"],
            cursor="hand2",
            padx=4,
            font=("Segoe UI", scaled_fn(9), "bold"),
            command=self._clear_input,
        )
        reg_font_fn(self._btn_clear, "Segoe UI", 9, "bold")
        self._var.trace_add("write", self._sync_visual)
        self.bind("<FocusIn>", lambda _e: self._on_focus(True, colors), add="+")
        self.bind("<FocusOut>", lambda _e: self._on_focus(False, colors), add="+")
        self._sync_visual()
        if is_search:
            tooltip_cls(
                self, "Saisissez un terme pour filtrer (Ctrl+F, Échap pour effacer)."
            )

    def _build_subwidgets(
        self,
        eff_ph: str,
        is_search: bool,
        colors: dict[str, str],
        scaled_fn: Callable[[int], int],
        reg_font_fn: Callable[..., Any],
        tooltip_cls: Any,
    ) -> None:
        """Construit le libellé recherche, le placeholder et le bouton effacer."""
        if is_search:
            lbl_ico = tk.Label(
                self.wrapper,
                text="Rechercher :",
                bg="#ffffff",
                fg=colors["muted"],
                font=("Segoe UI", scaled_fn(9), "bold"),
            )
            lbl_ico.pack(side="left", padx=(0, 6))
            reg_font_fn(lbl_ico, "Segoe UI", 9, "bold")
        super().pack(side="left", fill="x", expand=True)
        self._lbl_ph = tk.Label(
            self,
            text=eff_ph,
            bg="#ffffff",
            fg="#64748b",
            font=("Segoe UI", scaled_fn(9), "italic"),
            cursor="xterm",
        )
        reg_font_fn(self._lbl_ph, "Segoe UI", 9, "italic")
        self._lbl_ph.bind("<Button-1>", lambda _e: self.focus_set())
        self._attach_clear_and_bindings(
            is_search, colors, scaled_fn, reg_font_fn, tooltip_cls
        )

    def _sync_visual(self, *_args: Any) -> None:
        """Affiche ou masque le texte indicatif et le bouton d'effacement."""
        if self._var.get():
            self._lbl_ph.place_forget()
            if not self._btn_clear.winfo_manager():
                self._btn_clear.pack(side="right", padx=(4, 0))
        else:
            self._btn_clear.pack_forget()
            if self._lbl_ph.cget("text") and self.focus_displayof() is not self:
                self._lbl_ph.place(relx=0.0, rely=0.5, anchor="w")
            else:
                self._lbl_ph.place_forget()

    def _on_focus(self, focused: bool, colors: dict[str, str]) -> None:
        """Met en évidence la bordure lors de la prise de focus."""
        bd_color: str = colors["primary"] if focused else colors["border_strong"]
        self.wrapper.configure(
            highlightbackground=bd_color, highlightthickness=2 if focused else 1
        )
        self._sync_visual()

    def pack(self, **kwargs: Any) -> None:  # type: ignore[override]
        """Empaquette le conteneur encadré."""
        self.wrapper.pack(**kwargs)

    def pack_forget(self) -> None:
        """Masque le conteneur encadré."""
        self.wrapper.pack_forget()

    def grid(self, **kwargs: Any) -> None:  # type: ignore[override]
        """Place le conteneur encadré dans une grille."""
        self.wrapper.grid(**kwargs)

    def grid_forget(self) -> None:
        """Retire le conteneur encadré de la grille."""
        self.wrapper.grid_forget()
