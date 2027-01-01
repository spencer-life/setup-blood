"""Small offline setup fixtures shared by the template and its descendants."""

import json
import shutil
from pathlib import Path

from scripts.agent_map import validate
from scripts.project_init import MANAGED_FILES, apply_changes, build_plan

SOURCE = Path(__file__).resolve().parents[1]
METADATA = ".template/metadata.json"
MAP = "docs/agent-map.json"
INITIALIZED = json.loads((SOURCE / METADATA).read_text())["initialized"] is True
ROUTES = json.loads((SOURCE / MAP).read_text())["routes"]
NON_UI = INITIALIZED and not any(route["scope"] == "design" for route in ROUTES)


def navigation_fixture(root):
    """Copy actual route inputs, never the application, dependencies or local state."""
    errors = validate(SOURCE)
    if errors:
        raise ValueError(errors)
    files = {"AGENTS.md", "mise.toml", METADATA, MAP}
    for route in ROUTES:
        for read in route["reads"]:
            if "doc" in read:
                files.add(read["doc"].partition("#")[0])
    for relative in files:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE / relative, target)


def initialize_fixture(root):
    """Exercise the real source initializer, respecting an existing identity."""
    if INITIALIZED:
        return
    for relative in MANAGED_FILES:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE / relative, target)
    changes, _ = build_plan(
        root, "example", "private", "https://github.com/example/example.git"
    )
    apply_changes(root, changes)
