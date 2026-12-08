# Contrats d'interface `DesktopAppKit` (`desktop_app_kit`)

Document de référence pour l'intégration de `DesktopAppKit` dans les applications clientes (`AnonVault`, etc.).

## 1. Point d'entrée public (`desktop_app_kit`)
- `__version__: str` : version courante du paquet (`"0.1.0"`).

### Thèmes, zoom & accessibilité (`desktop_app_kit.theme`)
- `UI_COLORS: Dict[str, str]`, `BUTTON_STYLES: Dict[str, Tuple[str, str, str, int, str]]`.
- `HAS_CTK: bool`, `ctk: Any`, `UI_FONT_SCALE: float`, `SCREEN_READER_MODE: bool`.
- `set_screen_reader_mode(enabled: bool) -> bool` : active ou désactive le mode lecteur d'écran.
- `scaled_size(base_pt: int) -> int`, `register_scalable_font(widget: Any, family: str, base_pt: int, weight: str = "normal") -> Tuple[str, int, str]`.
- `checkbox_col_width() -> int`, `register_checkbox_tree(tree: ttk.Treeview) -> None` : dimensionnement et synchronisation au zoom de la colonne case à cocher `#0`.
- `load_saved_ui_font_scale(prefs_path: str) -> float`, `save_ui_font_scale(prefs_path: str, scale: float) -> None`, `set_ui_font_scale(new_scale: float, prefs_path: str = "") -> float`.
- `make_widget_keyboard_accessible(widget: Any, command: Optional[Callable[[], Any]] = None) -> None`.
- `configure_ttk_styles(root: tk.Misc) -> None` : configure les styles `Modern.Treeview` et `TScrollbar`.

### Widgets & conteneurs (`widgets`, `button_widgets`, `dropdown`, `dropdown_skin`, `entry_widget`, `scroll_area`)
- `AccessibleTooltip(widget: Any, text: str)` : infobulle survol souris et focus clavier.
- `CleanSegmentedTabs(parent: Any, options: List[Tuple[str, str]], variable: tk.StringVar, command: Optional[Callable[[str], None]] = None)` (`set_option_labels(labels_by_value)`).
- `CleanDropdown(parent: tk.Misc, variable: tk.StringVar, values: List[str], width: int = 260, command: Optional[Callable[[str], Any]] = None)`.
- `LabeledModernEntry(parent: tk.Misc, textvariable: Optional[tk.StringVar], width: int, placeholder: str, ...)`.
- `ScrollablePageContainer(parent: tk.Misc, bg_color: str, pad_x: int = 16, pad_y: int = 8)` (`reset_scroll()`).
- `make_styled_button(parent, text, command, variant="primary", tooltip="", height: int = 34) -> Any`.
- `set_button_enabled_style(btn: Any, enabled: bool, active_variant: str = "primary") -> None`.
- `make_stat_tile(parent, value_var, label, accent, bg_tint) -> tk.Frame`.
- `make_card(parent, title="", subtitle="", accent_color="") -> tk.Frame`.
- `make_modern_entry(parent, textvariable=None, width=240, placeholder="") -> Any`.
- `make_modern_dropdown(parent, variable, values, width=260, command=None) -> Any`.
## 2. Tableaux `Treeview` (`table_helpers`, `tree_columns`, `tree_prefs`, `tree_selection`, `tree_pager`, `tree_toolbar`)
- `TreeviewTableHelper` :
  - `enable_selection_checkboxes(tree: ttk.Treeview) -> None`
  - `bind_row_context_menu(tree: ttk.Treeview, actions_builder: Callable[[Tuple[str, ...]], List[Optional[Tuple[str, Callable[[], Any]]]]]) -> None`
  - `bind_trackpad_safe_toggle(tree: ttk.Treeview, on_toggle_row: Callable[[str], None]) -> None`
- `TreeviewColumnLayoutManager(tree: ttk.Treeview, table_id: str, prefs_path: str)` :
  - `attach_to_tree(tree: ttk.Treeview) -> TreeviewColumnLayoutManager` (classmethod)
  - `install_global_hook() -> None` (classmethod)
  - `get_visible_columns() -> List[str]`, `auto_fit_column(col_id: str) -> int`, `toggle_column_visibility(col_id: str) -> None`, `move_column_to_x(col_id: str, target_x: int) -> None`, `save_layout() -> None`, `apply_saved_layout() -> None`, `reset_to_default() -> None`, `open_columns_menu(x_root: int, y_root: int) -> None`.
- `install_selection_checkboxes(tree: ttk.Treeview) -> None`.
- `inject_tree_column_toolbar(tree: ttk.Treeview, mgr: Any) -> None`.
- `build_paginated_treeview(parent_card, columns, headers, on_toggle_row, on_space, on_prev, on_next, selectmode="extended") -> Tuple[ttk.Treeview, tk.StringVar, Any, Any]`.

## 3. Cycle de vie & intégration OS (`startup_error`, `power_manager`, `app_icon`, `desktop_shortcut`)
- `show_startup_error_dialog(exc: BaseException, details: str, app_title: str = "Application", ico_path: str = "") -> None`.
- `run_with_optional_error_dialog(app_loop_fn: Callable[[], None], enable_gui_errors: bool = False, app_title: str = "Application", ico_path: str = "") -> int`.
- `SystemSleepInhibitor(enabled: bool = True, refresh_interval: float = 30.0, app_name: str = "desktop_app", reason: str = "Traitement long en cours")` (gestionnaire de contexte `__enter__` / `__exit__`).
- `AppIconGenerator` :
  - `render_vector_icon(size: int = 512) -> Image.Image`
  - `load_and_crop_source(source_path: str, size: int = 512) -> Image.Image`
  - `export_icons(output_dir: str = "assets", base_name: str = "app_icon", source_image: str = "", svg_template: str = "") -> Tuple[str, str]`
- `DesktopShortcutInstaller` :
  - `resolve_desktop_dir() -> str`
  - `prepare_cache_busted_ico(assets_dir: str, ico_path: str, prefix: str = "app_icon_") -> str`
  - `create_windows_shortcut(desktop_dir, shortcut_name, target_path, working_dir, ico_path, description="", ico_prefix="app_icon_") -> str`
  - `create_linux_desktop_entry(desktop_dir, desktop_slug, app_name, exec_path, working_dir, png_path, comment="") -> str`
