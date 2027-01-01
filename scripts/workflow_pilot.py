#!/usr/bin/env python3
"""Check actual workflows with the optional pinned jactionlint pilot."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


def main(files: list[str] | None = None) -> int:
    root = Path.cwd()
    directory = root / ".github/workflows"
    if files is None:
        files = sorted(
            path.relative_to(root).as_posix()
            for path in directory.glob("*")
            if path.is_file() and path.suffix.lower() in {".yml", ".yaml"}
        )
    if not files:
        print("Intentionally inapplicable: no active GitHub workflow YAML files.")
        return 0
    pyflakes = shutil.which("pyflakes")
    if pyflakes is None:
        print(
            "Workflow pilot unavailable: Pyflakes is required for inline Python "
            "coverage; run the repository pilot task through Mise."
        )
        return 2
    try:
        result = subprocess.run(
            [
                "jactionlint",
                "--profile",
                "correctness",
                "--no-online",
                "--no-baseline",
                "--pyflakes",
                pyflakes,
                "--",
                *files,
            ],
            cwd=root,
            check=False,
        )
    except OSError as error:
        print(f"Workflow pilot unavailable: {error}")
        return 2
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or None))
