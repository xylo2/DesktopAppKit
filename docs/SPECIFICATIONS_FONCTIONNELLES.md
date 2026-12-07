# Spécifications fonctionnelles — `DesktopAppKit`

## 1. Objectif et périmètre
`DesktopAppKit` fournit un socle graphique et système réutilisable pour les applications
bureau Python sous **Windows** et **Linux**, basé sur **Tkinter** (avec amélioration
visuelle optionnelle via **CustomTkinter**).

## 2. Thèmes, zoom & accessibilité (`desktop_app_kit.theme`)
* **Palette unifiée** : couleurs sémantiques (`UI_COLORS`) et variantes de boutons
  (`primary`, `success`, `danger`, `danger_soft`, `ghost`, `secondary`) garantissant un
  contraste élevé, y compris à l'état désactivé.
* **Zoom dynamique persistant** : facteur d'échelle `UI_FONT_SCALE` borné entre `0.85` et
  `1.50`, enregistré dans `.ui_preferences.json` (`font_scale`) et appliqué en direct aux
  widgets enregistrés ainsi qu'à la hauteur des lignes `Modern.Treeview`.
* **Mode lecteur d'écran (`SCREEN_READER_MODE`)** : activable par `--screen-reader`,
  `ANONYMIZER_SCREEN_READER=1` ou `set_screen_reader_mode(True)`. Bascule automatiquement les
  composants personnalisés (`CleanDropdown`, `CleanSegmentedTabs`, boutons, cartes) vers des
  widgets natifs standards (`ttk.Combobox`, `tk.Button`, `tk.Frame`) exposés aux lecteurs
  d'écran OS.
* **Navigation clavier** : `make_widget_keyboard_accessible` active `takefocus=1` et relie
  `<Return>`, `<KP_Enter>` et `<space>` à l'action du widget.

## 3. Composants graphiques & conteneurs
* **`CleanDropdown` & `dropdown_skin`** : rendu antialiasé 4x par image PPM mise en cache,
  rognage automatique du libellé avec ellipse (`…`) avant la zone de flèche (`42 px`),
  menu flottant défilant au-delà de 10 entrées et ouverture clavier via `<Down>`.
* **`LabeledModernEntry`** : champ encadré avec libellé `Rechercher :` automatique selon le
  texte indicatif, infobulle d'aide et bouton d'effacement `✕`.
* **`CleanSegmentedTabs`** : onglets pilules avec mise à jour dynamique des libellés et
  compteurs (`set_option_labels`).
* **`ScrollablePageContainer`** : zone défilante adaptative masquant automatiquement les
  barres verticale et horizontale lorsqu'elles sont inutiles, avec support `Maj + Molette`.
## 4. Tableaux `Treeview` avancés
* **Cases à cocher & sélection glissée (`tree_selection.py`, `table_helpers.py`)** :
  colonne `#0` fixe (`28 px`) affichant `☐` / `☑` avec cochage global sur l'en-tête,
  sélection par plage au clavier via maintien d'`Espace` + flèches directionnelles,
  menu contextuel au clic droit (`<Button-3>`) et bascule sécurisée au double-clic gauche
  (compatible pavé tactile).
* **Disposition & persistance (`tree_columns.py`, `tree_prefs.py`, `tree_toolbar.py`)** :
  barre d'outils injectée au-dessus du tableau (`Colonnes ▾`, `Réinitialiser`),
  réorganisation par glisser-déposer d'en-tête, masquage/affichage de colonnes (au moins une
  colonne conservée visible), auto-ajustement au contenu au double-clic et sauvegarde par
  table dans `.ui_preferences.json` (`tree_layouts`).
* **Pagination (`tree_pager.py`)** : `build_paginated_treeview` assemble le tableau, les
  ascenseurs auto-masqués, le raccourci `Ctrl+A` et la barre `< Précédent` / `Suivant >`.

## 5. Cycle de vie & intégration OS
* **Erreur critique au démarrage (`startup_error.py`)** : intercepte les exceptions fatales,
  affiche la pile technique dans une fenêtre dédiée avec bouton `Copier l'erreur`.
* **Inhibition de mise en veille (`power_manager.py`)** : gestionnaire de contexte
  `SystemSleepInhibitor` utilisant `SetThreadExecutionState` avec thread de maintien sous
  Windows et `systemd-inhibit` sous Linux, avec restauration garantie à la sortie.
* **Icônes & raccourcis bureau (`app_icon.py`, `desktop_shortcut.py`)** : génération SVG,
  PNG et ICO multi-résolutions (16 à 256 px) avec détourage automatique d'image source, et
  création de raccourcis `.lnk` (avec contournement SHA-256 du cache d'icônes Windows) ou
  `.desktop` sous Linux.
