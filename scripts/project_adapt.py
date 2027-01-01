#!/usr/bin/env python3
"""Adapt generated-project navigation and select matching stack specialists."""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
from pathlib import Path

try:
    from scripts.agent_map import adapt, validate
    from scripts.project_files import stage_bytes
    from scripts.project_skills import placements
except ModuleNotFoundError:
    from agent_map import adapt, validate
    from project_files import stage_bytes
    from project_skills import placements

BROWSER_GUIDANCE_PATTERN = (
    r"(?m)^- For local website inspection,[^\n]*(?:\n  [^\n]*)*\n"
)


def plan(root: Path, scope: str) -> dict[str, str]:
    if scope not in {"ui", "undecided", "established-non-ui"}:
        raise ValueError("choose the whole project's scope, not the current task")
    metadata = json.loads((root / ".template/metadata.json").read_text())
    if metadata.get("initialized") is not True:
        raise ValueError("initialize the generated project first")
    errors = validate(root)
    if errors:
        raise ValueError("; ".join(errors))
    data = adapt(json.loads((root / "docs/agent-map.json").read_text()), scope)
    agents = (root / "AGENTS.md").read_text()
    browser_guidance = re.search(BROWSER_GUIDANCE_PATTERN, agents)
    browser_guidance = browser_guidance.group() if browser_guidance else ""
    start = agents.find("- For new projects, follow")
    end = agents.find("- Use or reuse an issue", start)
    if start >= 0 and end > start:
        agents = (
            agents[:start]
            + (
                "- Adapt project guidance to the actual stack and workflow using\n"
                "  [Project adaptation](docs/project-adaptation.md).\n"
            )
            + agents[end:]
        )
    if scope == "established-non-ui":
        agents = agents.replace(
            "Select all relevant routes, including `motion`\nfor every motion task.",
            "Select all relevant project routes.",
        )
        agents = re.sub(BROWSER_GUIDANCE_PATTERN, "", agents)
    elif browser_guidance and browser_guidance not in agents:
        anchor = "  [Project adaptation](docs/project-adaptation.md).\n"
        if anchor in agents:
            agents = agents.replace(anchor, anchor + browser_guidance, 1)
    return {
        "docs/agent-map.json": json.dumps(data, indent=2) + "\n",
        "AGENTS.md": agents,
    }


def apply_changes(root: Path, changes: dict[str, str]) -> None:
    """Stage the navigation files and restore originals if either write fails."""
    allowed = {"docs/agent-map.json", "AGENTS.md"}
    root = root.resolve()
    originals: dict[Path, tuple[bytes, int]] = {}
    staged: dict[Path, Path] = {}
    applied: list[Path] = []
    try:
        for relative in changes:
            if relative not in allowed:
                raise ValueError(f"unsafe output path: {relative}")
            destination = root / relative
            cursor = root
            for component in Path(relative).parts:
                cursor = cursor / component
                if cursor.is_symlink():
                    raise ValueError(f"refusing to write through a symlink: {relative}")
            if not destination.resolve().is_relative_to(root):
                raise ValueError(f"unsafe output path: {relative}")
            if not destination.is_file():
                raise ValueError(f"refusing to replace a non-file: {relative}")
            originals[destination] = (
                destination.read_bytes(),
                stat.S_IMODE(destination.stat().st_mode),
            )

        for relative, content in changes.items():
            destination = root / relative
            staged[destination] = stage_bytes(
                destination, content.encode("utf-8"), originals[destination][1]
            )

        try:
            for destination, temporary in staged.items():
                os.replace(temporary, destination)
                applied.append(destination)
        except OSError:
            for destination in reversed(applied):
                original, mode = originals[destination]
                rollback = stage_bytes(destination, original, mode)
                try:
                    os.replace(rollback, destination)
                finally:
                    rollback.unlink(missing_ok=True)
            raise
    finally:
        for temporary in staged.values():
            temporary.unlink(missing_ok=True)


def apply_adaptation(
    root: Path,
    changes: dict[str, str],
    moves: list[tuple[Path, Path]],
) -> None:
    """Revert our moves if any placement or navigation write fails."""
    moved = []
    try:
        for source, destination in moves:
            if destination.exists() or destination.is_symlink():
                raise ValueError(f"skill destination occupied: {destination}")
            destination.parent.mkdir(exist_ok=True)
            source.rename(destination)
            moved.append((source, destination))
        apply_changes(root, changes)
    except BaseException:
        for source, destination in reversed(moved):
            destination.rename(source)
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scope", required=True, choices=("ui", "undecided", "established-non-ui")
    )
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = Path.cwd()
    changes = plan(root, args.scope)
    for relative in changes:
        path = root / relative
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"unsafe output path: {relative}")
    changes = {
        name: text
        for name, text in changes.items()
        if (root / name).read_text(encoding="utf-8") != text
    }
    moves = placements(root, args.scope)
    if not changes and not moves:
        print("Navigation and skills already adapted. No changes.")
        return
    for relative in changes:
        print(relative)
    for source, destination in moves:
        print(f"{source.relative_to(root)} -> {destination.relative_to(root)}")
    if args.apply:
        apply_adaptation(root, changes, moves)
    print("Review navigation and skill selection before setup is complete.")


if __name__ == "__main__":
    main()
