# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Point d'entrée du lanceur de tests DesktopAppKit déléguant à tests_runner."""

import os
import sys
from typing import List, Optional

ROOT_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR: str = os.path.join(ROOT_DIR, "src")
LOCAL_TESTS_RUNNER: str = os.path.join(os.path.dirname(ROOT_DIR), "TestsRunner", "src")
for _p in (ROOT_DIR, SRC_DIR, LOCAL_TESTS_RUNNER):
    if os.path.isdir(_p):
        if _p in sys.path:
            sys.path.remove(_p)
        sys.path.insert(0, _p)

from tests_runner import run_cli  # noqa: E402


def main(argv: Optional[List[str]] = None) -> int:
    """Délègue l'exécution CLI complète à tests_runner."""
    raw_argv: List[str] = list(sys.argv[1:] if argv is None else argv)
    return run_cli(project_root=ROOT_DIR, argv=raw_argv)


if __name__ == "__main__":
    sys.exit(main())
