# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Boîte de dialogue d'erreur critique au démarrage d'une application Tkinter."""

import os
import tkinter as tk
from typing import Callable


def _copy_error_text(root: tk.Tk, full_msg: str) -> None:
    """Copie le diagnostic complet dans le presse-papier."""
    root.clipboard_clear()
    root.clipboard_append(full_msg)
    root.update()


def _build_startup_error_actions(root: tk.Tk, full_msg: str) -> None:
    """Construit la barre inférieure d'actions (Copier / Fermer)."""
    bar = tk.Frame(root, bg="#f8fafc", padx=16, pady=10)
    bar.pack(fill="x")
    tk.Button(
        bar,
        text="Copier l'erreur",
        command=lambda: _copy_error_text(root, full_msg),
        bg="#2563eb",
        fg="#ffffff",
        relief="flat",
        padx=14,
        pady=7,
        font=("Segoe UI", 9, "bold"),
    ).pack(side="left")
    tk.Button(
        bar,
        text="Fermer",
        command=root.destroy,
        bg="#e2e8f0",
        fg="#0f172a",
        relief="flat",
        padx=14,
        pady=7,
        font=("Segoe UI", 9),
    ).pack(side="right")


def _build_startup_error_widgets(root: tk.Tk, full_msg: str) -> None:
    """Construit les widgets de la fenêtre d'erreur critique."""
    hdr = tk.Frame(root, bg="#dc2626", padx=16, pady=12)
    hdr.pack(fill="x")
    tk.Label(
        hdr,
        text="Une erreur est survenue au démarrage",
        bg="#dc2626",
        fg="#ffffff",
        font=("Segoe UI", 11, "bold"),
    ).pack(anchor="w")
    txt = tk.Text(
        root,
        wrap="word",
        font=("Consolas", 9),
        bg="#ffffff",
        fg="#0f172a",
        relief="solid",
        bd=1,
        padx=10,
        pady=8,
    )
    txt.pack(fill="both", expand=True, padx=16, pady=(12, 8))
    txt.insert("1.0", full_msg)
    txt.configure(state="disabled")
    _build_startup_error_actions(root, full_msg)


def show_startup_error_dialog(
    exc: BaseException,
    details: str,
    app_title: str = "Application",
    ico_path: str = "",
) -> None:
    """Affiche une boîte de dialogue d'erreur critique au démarrage."""
    root = tk.Tk()
    root.title(f"Erreur au démarrage — {app_title}")
    root.geometry("680x420")
    root.configure(bg="#f8fafc")
    if os.name == "nt" and ico_path and os.path.isfile(ico_path):
        try:
            root.iconbitmap(default=ico_path)
        except tk.TclError:
            pass
    msg: str = f"Erreur : {exc}\n\nDétails techniques :\n{details.strip()}"
    _build_startup_error_widgets(root, msg)
    root.mainloop()


def run_with_optional_error_dialog(
    app_loop_fn: Callable[[], None],
    enable_gui_errors: bool = False,
    app_title: str = "Application",
    ico_path: str = "",
) -> int:
    """Exécute la boucle principale Tkinter avec capture d'erreur optionnelle."""
    if not enable_gui_errors:
        app_loop_fn()
        return 0
    try:
        app_loop_fn()
        return 0
    except Exception as exc:
        import traceback

        show_startup_error_dialog(
            exc, traceback.format_exc(), app_title=app_title, ico_path=ico_path
        )
        return 1
