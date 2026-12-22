# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Point d'entrée public de DesktopAppKit."""

__version__: str = "0.1.0"

from desktop_app_kit.app_icon import AppIconGenerator
from desktop_app_kit.desktop_shortcut import DesktopShortcutInstaller
from desktop_app_kit.dropdown import CleanDropdown, make_modern_dropdown
from desktop_app_kit.entry_widget import LabeledModernEntry
from desktop_app_kit.power_manager import SystemSleepInhibitor
from desktop_app_kit.scroll_area import ScrollablePageContainer
from desktop_app_kit.startup_error import (
    run_with_optional_error_dialog,
    show_startup_error_dialog,
)
from desktop_app_kit.table_helpers import TreeviewTableHelper
from desktop_app_kit.theme import (
    BUTTON_STYLES,
    HAS_CTK,
    SCREEN_READER_MODE,
    UI_COLORS,
    UI_FONT_SCALE,
    configure_ttk_styles,
    ctk,
    load_saved_ui_font_scale,
    make_widget_keyboard_accessible,
    register_scalable_font,
    save_ui_font_scale,
    scaled_size,
    set_screen_reader_mode,
    set_ui_font_scale,
)
from desktop_app_kit.tree_columns import TreeviewColumnLayoutManager
from desktop_app_kit.tree_pager import build_paginated_treeview
from desktop_app_kit.tree_selection import install_selection_checkboxes
from desktop_app_kit.tree_toolbar import inject_tree_column_toolbar
from desktop_app_kit.widgets import (
    AccessibleTooltip,
    CleanSegmentedTabs,
    make_card,
    make_modern_entry,
    make_stat_tile,
    make_styled_button,
    set_button_enabled_style,
)

__all__ = [
    "__version__",
    "AccessibleTooltip",
    "AppIconGenerator",
    "BUTTON_STYLES",
    "CleanDropdown",
    "CleanSegmentedTabs",
    "DesktopShortcutInstaller",
    "HAS_CTK",
    "LabeledModernEntry",
    "SCREEN_READER_MODE",
    "ScrollablePageContainer",
    "SystemSleepInhibitor",
    "TreeviewColumnLayoutManager",
    "TreeviewTableHelper",
    "UI_COLORS",
    "UI_FONT_SCALE",
    "build_paginated_treeview",
    "configure_ttk_styles",
    "ctk",
    "inject_tree_column_toolbar",
    "install_selection_checkboxes",
    "load_saved_ui_font_scale",
    "make_card",
    "make_modern_dropdown",
    "make_modern_entry",
    "make_stat_tile",
    "make_styled_button",
    "make_widget_keyboard_accessible",
    "register_scalable_font",
    "run_with_optional_error_dialog",
    "save_ui_font_scale",
    "scaled_size",
    "set_button_enabled_style",
    "set_screen_reader_mode",
    "set_ui_font_scale",
    "show_startup_error_dialog",
]
