# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Point d'entrée du lanceur de tests DesktopAppKit déléguant à tests_runner."""

import argparse
import os
import sys
from typing import List, Optional

ROOT_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR: str = os.path.join(ROOT_DIR, "src")
for _p in (ROOT_DIR, SRC_DIR):
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)

from tests_runner import run_cli  # noqa: E402


def build_arg_parser() -> argparse.ArgumentParser:
    """Construit le parseur CLI exposant les options de TestsRunner."""
    parser = argparse.ArgumentParser(description="Lanceur de tests DesktopAppKit")
    parser.add_argument("--fix", action="store_true", help="Insère SPDX et docstrings")
    parser.add_argument("--min-coverage", type=float, default=None, help="Seuil minimal")
    parser.add_argument("--no-clipboard", action="store_true", help="Sans presse-papiers")
    parser.add_argument("--report-file", type=str, default=None, help="Fichier rapport")
    parser.add_argument("--coverage-file", type=str, default=None, help="Fichier couverture")
    parser.add_argument("--failed-tests", type=str, default="", help="Tests en échec")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Analyse les arguments CLI et délègue l'exécution à tests_runner."""
    raw_argv: List[str] = list(sys.argv[1:] if argv is None else argv)
    build_arg_parser().parse_known_args(raw_argv)
    return run_cli(project_root=ROOT_DIR, argv=raw_argv)


if __name__ == "__main__":
    sys.exit(main())
