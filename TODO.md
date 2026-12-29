# TODO — Plan d'amélioration (`DesktopAppKit`)

Suivi des évolutions validées pour garantir la fiabilité des préférences utilisateur, la clarté des interactions clavier dans les tableaux et la pertinence des tests.

## Priorité haute
- [ ] **Clarifier la sélection clavier étendue et les gestes dans les tableaux** :
  - Remplacer le partage implicite d'état lors de la sélection glissée (`Espace + Flèches`) par un contrat explicite entre la sélection et la pagination (`tree_selection.py`, `tree_pager.py`).
  - Découper `test_selection_checkboxes_keyboard_and_context_menu` (< 50 lignes) en vérifications courtes fondées sur de vrais gestes utilisateur (double-clic ligne vs en-tête/case `#0`, `Ctrl+A`, adaptation de la largeur de `#0` au zoom) et retirer les appels sans assertion concrète.

## Priorité moyenne
- [ ] **Supprimer l'ancien outil de vérification redondant** :
  - Retirer `tools/check_code_rules.py` (et son test associé dans `tests/test_tools_and_dialogs.py`), désormais intégralement pris en charge par `TestsRunner`.
