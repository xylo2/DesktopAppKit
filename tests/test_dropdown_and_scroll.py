# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Tests unitaires pour CleanDropdown, dropdown_skin et ScrollablePageContainer."""

import tkinter as tk
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from desktop_app_kit import (
    CleanDropdown,
    ScrollablePageContainer,
    make_modern_dropdown,
    set_screen_reader_mode,
)
from desktop_app_kit.dropdown_skin import fit_dropdown_label, hex_to_rgb


class TestDropdownAndScroll(unittest.TestCase):
    """Vérifie le sélecteur déroulant antialiasé et le conteneur défilant."""

    def setUp(self) -> None:
        """Initialise la fenêtre racine Tk cachée."""
        self.root = tk.Tk()
        self.root.withdraw()
        set_screen_reader_mode(False)

    def tearDown(self) -> None:
        """Détruit la fenêtre racine Tk."""
        set_screen_reader_mode(False)
        self.root.destroy()

    def test_dropdown_skin_and_clean_dropdown(self) -> None:
        """Vérifie le rognage de texte, l'ouverture et la sélection."""
        self.assertEqual(hex_to_rgb("#2563eb"), (37, 99, 235))
        self.assertEqual(hex_to_rgb("invalid"), (255, 255, 255))
        shortened: str = fit_dropdown_label(
            "Un texte extrêmement long pour la zone", 70, 9
        )
        self.assertTrue(shortened.endswith("…"))
        self.assertEqual(fit_dropdown_label("", 70, 9), "")

        chosen: list[str] = []
        var = tk.StringVar(value="Option 1")
        dd = make_modern_dropdown(
            self.root,
            var,
            [f"Option {i}" for i in range(1, 14)],
            width=180,
            command=chosen.append,
        )
        self.assertIsInstance(dd, CleanDropdown)
        dd.pack()
        dd._set_hover(True)
        dd._set_hover(False)
        dd._toggle_menu()
        self.assertIsNotNone(dd._popup)
        dd._toggle_menu()
        self.assertIsNone(dd._popup)
        dd._open_menu()
        dd._choose("Option 3")
        self.assertEqual(dd.get(), "Option 3")
        self.assertEqual(chosen, ["Option 3"])
        dd.set("Option 2")
        dd.configure(
            values=["Option A", "Option B"],
            width=220,
            font=("Segoe UI", 9),
            command=chosen.append,
        )
        self.assertEqual(dd.get(), "Option 2")
        with patch(
            "desktop_app_kit.dropdown.render_rounded_dropdown_image", return_value=None
        ):
            dd._redraw_skin()
        dd.configure(values=[])
        dd._open_menu()
        self.assertIsNone(dd._popup)

    def test_scrollable_page_container(self) -> None:
        """Vérifie le masquage automatique des barres et reset_scroll."""
        scroller = ScrollablePageContainer(self.root, bg_color="#ffffff")
        scroller.pack(fill="both", expand=True)
        tk.Label(scroller.inner, text="Contenu test").pack()
        scroller._on_inner_configure()
        scroller._on_canvas_configure()
        scroller.reset_scroll()
        self.assertFalse(scroller.v_scroll.winfo_ismapped())
        self.assertFalse(scroller.h_scroll.winfo_ismapped())
        with (
            patch.multiple(
                scroller.canvas,
                winfo_width=lambda: 100,
                winfo_height=lambda: 100,
            ),
            patch.multiple(
                scroller.inner,
                winfo_reqwidth=lambda: 400,
                winfo_reqheight=lambda: 400,
            ),
        ):
            scroller._sync_scroll_region()
            self.assertEqual(
                scroller._on_shift_wheel(SimpleNamespace(delta=-120)), "break"
            )
