# DesktopAppKit

[![CI](https://github.com/xylo2/DesktopAppKit/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xylo2/DesktopAppKit/actions/workflows/ci.yml)

Socle générique réutilisable pour applications bureau Python (Windows & Linux) fondé sur
**Tkinter / CustomTkinter**, distribué sous licence libre **GNU GPL v3**.

## Fonctionnalités principales

* **Thèmes, zoom & accessibilité** : palette centralisée (`UI_COLORS`), styles de boutons
  contrastés, mise à l'échelle dynamique des polices mémorisée dans `.ui_preferences.json`,
  mode lecteur d'écran natif (`SCREEN_READER_MODE`) et navigation clavier complète (`Tab`,
  `Entrée`, `Espace`, `Échap`).
* **Composants graphiques épurés** : infobulles accessibles (`AccessibleTooltip`), onglets
  pilules (`CleanSegmentedTabs`), sélecteurs déroulants antialiasés (`CleanDropdown`),
  champs de saisie avec bouton d'effacement (`LabeledModernEntry`) et conteneur défilant
  à barres auto-masquées (`ScrollablePageContainer`).
* **Tableaux `Treeview` avancés** : colonne compacte de cases à cocher (`#0`, 28 px),
  sélection glissée clavier (`Espace + Flèches`), menus contextuels clic droit, pagination,
  réorganisation par glisser-déposer et persistance des largeurs/visibilités.
* **Cycle de vie & intégration OS** : dialogue d'erreur critique au démarrage, inhibition
  multiplateforme de mise en veille (`SystemSleepInhibitor`), génération d'icônes
  multi-résolutions (SVG/PNG/ICO) et création de raccourcis bureau Windows/Linux.

## Installation & Tests

    pip install -e ".[dev]"
    python tools/run_tests_clip.py

## Documentation

* **Spécifications fonctionnelles** : `docs/SPECIFICATIONS_FONCTIONNELLES.md`
* **Contrats d'interface publics** : `docs/DESKTOP_APP_KIT_INTERFACE.md`
