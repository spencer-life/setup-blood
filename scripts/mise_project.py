#!/usr/bin/env python3
"""Run reviewed repository mise config with isolated project tool state."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def environment(root: Path, inherited: dict[str, str]) -> dict[str, str]:
    state = root / ".repo-state/mise"
    config = state / "config"
    config.mkdir(parents=True, exist_ok=True)
    original = Path(
        inherited.get(
            "MISE_CONFIG_DIR",
            str(
                Path(inherited.get("XDG_CONFIG_HOME", str(Path.home() / ".config")))
                / "mise"
            ),
        )
    )
    temporary = config / "config.toml"
    temporary.write_text(
        "[task_config]\nincludes = []\n[settings]\ntask.disable_paths = ["
        + json.dumps(str(original / "tasks"))
        + "]\n"
    )
    env = dict(inherited)
    for name in (
        "MISE_CONFIG_FILE",
        "MISE_ENV",
        "MISE_GLOBAL_CONFIG_ROOT",
        "MISE_OVERRIDE_CONFIG_FILENAMES",
        "MISE_OVERRIDE_TOOL_VERSIONS_FILENAMES",
    ):
        env.pop(name, None)
    for name, path in {
        "MISE_CONFIG_DIR": config,
        "MISE_GLOBAL_CONFIG_FILE": temporary,
        "MISE_SYSTEM_CONFIG_FILE": temporary,
        "MISE_CEILING_PATHS": root.parent,
        "MISE_DATA_DIR": state / "data",
        "MISE_CACHE_DIR": state / "cache",
        "MISE_STATE_DIR": state / "state",
        "UV_CACHE_DIR": state / "uv-cache",
    }.items():
        env[name] = str(path)
    env["MISE_TRUSTED_CONFIG_PATHS"] = str(root) + os.pathsep + str(config)
    return env


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    binary = shutil.which("mise")
    if binary is None:
        raise SystemExit("mise is required; install it from the official source")
    return subprocess.run(
        [binary, *sys.argv[1:]],
        cwd=root,
        env=environment(root, dict(os.environ)),
        check=False,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
