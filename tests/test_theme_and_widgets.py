# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Tests unitaires pour desktop_app_kit.theme, widgets et entry_widget."""

import os
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch
from desktop_app_kit import (
    AccessibleTooltip,
    CleanSegmentedTabs,
    LabeledModernEntry,
    configure_ttk_styles,
    load_saved_ui_font_scale,
    make_card,
    make_modern_dropdown,
    make_modern_entry,
    make_stat_tile,
    make_styled_button,
    register_scalable_font,
    save_ui_font_scale,
    scaled_size,
    set_button_enabled_style,
    set_screen_reader_mode,
    set_ui_font_scale,
)
import desktop_app_kit.widgets as _widgets


class _FakeCTkWidget(tk.Frame):
    """Widget factice simulant CTkButton et CTkFrame pour les tests."""

    def __init__(self, master: tk.Misc, **kwargs: object) -> None:
        """Initialise le conteneur factice en ignorant les options CTk."""
        super().__init__(master)
        self.last_cfg: dict[str, object] = dict(kwargs)

    def configure(self, **kwargs: object) -> None:  # type: ignore[override]
        """Mémorise les options passées sans appeler Tcl."""
        self.last_cfg.update(kwargs)


class _FakeCTkModule:
    """Module CustomTkinter factice exposant CTkButton et CTkFrame."""

    CTkButton = _FakeCTkWidget
    CTkFrame = _FakeCTkWidget


class TestThemeAndWidgets(unittest.TestCase):
    """Vérifie le zoom, le mode lecteur d'écran, les boutons, onglets et entrées."""

    def setUp(self) -> None:
        """Crée une fenêtre Tk cachée et réinitialise le zoom à 1.0."""
        self.root = tk.Tk()
        self.root.withdraw()
        set_screen_reader_mode(True)
        set_ui_font_scale(1.0)

    def tearDown(self) -> None:
        """Restaure les réglages et détruit la fenêtre Tk."""
        set_ui_font_scale(1.0)
        set_screen_reader_mode(False)
        self.root.destroy()

    def test_font_scale_persistence_and_screen_reader_widgets(self) -> None:
        """Vérifie la sauvegarde du zoom et les widgets en mode lecteur d'écran."""
        with tempfile.TemporaryDirectory() as tmp:
            prefs: str = os.path.join(tmp, ".ui_preferences.json")
            save_ui_font_scale(prefs, 1.25)
            set_ui_font_scale(1.0)
            self.assertAlmostEqual(load_saved_ui_font_scale(prefs), 1.25)
            self.assertGreater(scaled_size(10), 10)
            configure_ttk_styles(self.root)
            lbl = tk.Label(self.root, text="Test")
            register_scalable_font(lbl, "Segoe UI", 10, "bold")
            self.assertAlmostEqual(set_ui_font_scale(1.1, prefs), 1.1)

            dd_var = tk.StringVar(value="A")
            cb = make_modern_dropdown(
                self.root, dd_var, ["A", "B"], command=lambda _v: None
            )
            self.assertIsNotNone(cb)

    def test_buttons_tabs_tiles_cards_and_entry(self) -> None:
        """Vérifie le rendu et les interactions en modes standard, lecteur et CTk."""
        for sr_flag in (True, False):
            set_screen_reader_mode(sr_flag)
            clicked: list[str] = []
            card = make_card(
                self.root, title="Titre", subtitle="Sous-titre", accent_color="#2563eb"
            )
            self.root.update_idletasks()
            card.event_generate("<Configure>", width=420, height=120)
            for variant in ("primary", "danger_soft", "ghost", "secondary"):
                btn = make_styled_button(
                    card,
                    "Action",
                    lambda: clicked.append("ok"),
                    variant=variant,
                    tooltip="Aide",
                )
                set_button_enabled_style(btn, False, active_variant=variant)
                set_button_enabled_style(btn, True, active_variant=variant)
            tip = AccessibleTooltip(card, "Infobulle test")
            tip.show()
            tip.hide()

            tab_var = tk.StringVar(value="a")
            tabs = CleanSegmentedTabs(
                card,
                [("Onglet A", "a"), ("Onglet B", "b")],
                tab_var,
                command=clicked.append,
            )
            tabs.set_option_labels({"a": "Onglet A (3)"})
            tabs._select("b")
            self.assertEqual(tab_var.get(), "b")

        with (
            patch.object(_widgets, "HAS_CTK", True),
            patch.object(_widgets, "ctk", _FakeCTkModule),
        ):
            set_screen_reader_mode(False)
            ctk_card = make_card(
                self.root, title="CTk", subtitle="Sub", accent_color="#2563eb"
            )
            ctk_btn = make_styled_button(ctk_card, "CTk Btn", lambda: None)
            set_button_enabled_style(ctk_btn, False)
            ctk_tabs = CleanSegmentedTabs(
                ctk_card, [("A", "a"), ("B", "b")], tk.StringVar(value="a")
            )
            ctk_tabs._select("b")

        tile = make_stat_tile(
            self.root, tk.StringVar(value="42"), "Compteur", "#2563eb", "#eff6ff"
        )
        self.assertIsNotNone(tile)
        entry_v = tk.StringVar(value="initial")
        ent = make_modern_entry(
            self.root, textvariable=entry_v, placeholder="Rechercher..."
        )
        self.assertIsInstance(ent, LabeledModernEntry)
        ent._on_focus(True, {"primary": "#2563eb", "border_strong": "#94a3b8"})
        ent._btn_clear.invoke()
        self.assertEqual(entry_v.get(), "")
        ent._on_focus(False, {"primary": "#2563eb", "border_strong": "#94a3b8"})
        ent.pack()
        ent.pack_forget()
        grid_box = tk.Frame(self.root)
        ent_grid = make_modern_entry(
            grid_box, textvariable=tk.StringVar(), placeholder="Autre"
        )
        ent_grid.grid(row=0, column=0)
        ent_grid.grid_forget()
