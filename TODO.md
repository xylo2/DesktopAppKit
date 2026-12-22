# TODO — Plan d'amélioration (`DesktopAppKit`)

Suivi des évolutions validées pour garantir la fiabilité des préférences utilisateur, la clarté des interactions clavier dans les tableaux et la pertinence des tests.

## Priorité haute
- [ ] **Unifier l'enregistrement des préférences utilisateur** :
  - Mettre en place un gestionnaire unique et sécurisé (écriture atomique) pour sauvegarder le niveau de zoom et la disposition des colonnes des tableaux sans risque d'écrasement mutuel.
  - Ajouter un test garantissant la coexistence du zoom et des réglages de tableaux lors de sauvegardes croisées, et renforcer les vérifications sur le rendu réel des composants (compteurs, listes déroulantes accessibles).

## Priorité moyenne
- [ ] **Clarifier la sélection clavier étendue et les gestes dans les tableaux** :
  - Remplacer le partage implicite d'état lors de la sélection glissée (`Espace + Flèches`) par un contrat explicite entre la sélection et la pagination.
  - Découper le test monolithique des tableaux en vérifications courtes fondées sur de vrais gestes utilisateur (double-clic ligne vs en-tête/case `#0`, `Ctrl+A`, adaptation de la largeur de `#0` au zoom) et retirer les appels sans assertion concrète.

## Priorité basse
- [ ] **Supprimer l'ancien outil de vérification redondant** :
  - Retirer `tools/check_code_rules.py` (et son test associé), désormais intégralement pris en charge par `TestsRunner`.
