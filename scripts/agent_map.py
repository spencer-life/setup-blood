#!/usr/bin/env python3
"""Offline navigation validation; never interprets routes as authority."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path


def anchors(text: str) -> set[str]:
    """GitHub-style heading slugs, including duplicate heading suffixes."""
    result: set[str] = set()
    counts: dict[str, int] = {}
    for heading in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M):
        slug = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        result.add(f"{slug}-{count}" if count else slug)
    return result


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads((root / "docs/agent-map.json").read_text())
        tasks = tomllib.loads((root / "mise.toml").read_text()).get("tasks", {})
    except (OSError, ValueError) as exc:
        return [f"agent map: {exc}"]
    if (
        not isinstance(data, dict)
        or set(data) != {"version", "routes"}
        or type(data.get("version")) is not int
        or data["version"] != 1
        or not isinstance(data.get("routes"), list)
        or not data["routes"]
    ):
        return ["agent map: invalid version 1 schema"]
    graph: dict[str, list[str]] = {}
    for route in data["routes"]:
        if (
            not isinstance(route, dict)
            or set(route) != {"id", "trigger", "scope", "reads", "tasks"}
            or not isinstance(route.get("id"), str)
            or not re.fullmatch(r"[a-z][a-z0-9-]*", route["id"])
            or not isinstance(route.get("trigger"), str)
            or not route["trigger"].strip()
            or route.get("scope") not in ("project", "template", "design")
            or not isinstance(route.get("reads"), list)
            or not route["reads"]
            or not isinstance(route.get("tasks"), list)
        ):
            errors.append("agent map: invalid route schema")
            continue
        key = route["id"]
        if key in graph:
            errors.append(f"agent map: duplicate ID {key}")
        graph.setdefault(key, [])
        for task in route["tasks"]:
            if not isinstance(task, str) or task not in tasks:
                errors.append(f"agent map: missing task {task!r}")
        for entry in route["reads"]:
            if (
                not isinstance(entry, dict)
                or set(entry) - {"doc", "route", "when"}
                or ("doc" in entry) == ("route" in entry)
                or (
                    "when" in entry
                    and (
                        not isinstance(entry["when"], str) or not entry["when"].strip()
                    )
                )
            ):
                errors.append(f"agent map: invalid read/condition in {key}")
                continue
            target = entry.get("route", entry.get("doc"))
            if not isinstance(target, str) or not target:
                errors.append(f"agent map: invalid reference in {key}")
                continue
            if "route" in entry:
                graph[key].append(target)
                continue
            path, _, anchor = target.partition("#")
            parts = Path(path).parts
            if (
                not parts
                or Path(path).is_absolute()
                or ".." in parts
                or "\\" in path
                or ":" in path
                or "//" in path
                or not path.endswith(".md")
                or not (root / path).resolve().is_relative_to(root.resolve())
            ):
                errors.append(f"agent map: invalid path {target}")
            elif not (root / path).is_file():
                errors.append(f"agent map: missing doc {path}")
            elif "#" in target and anchor not in anchors((root / path).read_text()):
                errors.append(f"agent map: missing anchor {target}")
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(key: str) -> None:
        if key in visiting:
            errors.append(f"agent map: cyclic route {key}")
            return
        if key in visited:
            return
        visiting.add(key)
        for target in graph[key]:
            if target not in graph:
                errors.append(f"agent map: unknown route {target}")
            else:
                visit(target)
        visiting.remove(key)
        visited.add(key)

    for key in graph:
        visit(key)
    try:
        if "(docs/agent-map.json)" not in (root / "AGENTS.md").read_text():
            errors.append("agent map: root AGENTS.md must link docs/agent-map.json")
    except OSError:
        errors.append("agent map: missing root AGENTS.md")
    return errors


def adapt(data: dict, scope: str) -> dict:
    """Prune navigation only; backend tasks do not establish project scope."""
    removed = {
        r["id"]
        for r in data["routes"]
        if r["scope"] == "template"
        or (scope == "established-non-ui" and r["scope"] == "design")
    }
    return {
        "version": data["version"],
        "routes": [
            {
                **r,
                "reads": [e for e in r["reads"] if e.get("route") not in removed],
                "tasks": [t for t in r["tasks"] if t != "project:init"],
            }
            for r in data["routes"]
            if r["id"] not in removed
        ],
    }
