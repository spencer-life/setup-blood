#!/usr/bin/env python3
"""Safely turn a project-template checkout into a project repository."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    from scripts.project_files import stage_bytes
except ModuleNotFoundError:
    from project_files import stage_bytes

TEMPLATE_REPOSITORY = "spencer-life/project-template"
MANAGED_FILES = (
    "README.md",
    ".github/workflows/ci.yml",
    "renovate.json",
)
PUBLIC_VARIANTS = {
    ".github/workflows/ci.yml": ".template/ci.public.yml",
    "renovate.json": ".template/renovate.public.json",
}
NAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._-]{0,98}[A-Za-z0-9])?$")


class InitError(Exception):
    """An initialization precondition failed."""


@dataclass(frozen=True)
class Change:
    path: str
    content: bytes | None


def github_repository(remote: str) -> str:
    """Return owner/repo for a GitHub HTTPS or SSH remote URL."""
    patterns = (
        r"https?://(?:[^/@]+@)?github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$",
        r"(?:[^/@]+@)?github\.com:([^/]+)/([^/]+?)(?:\.git)?/?$",
        r"ssh://(?:[^/@]+@)?github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$",
    )
    for pattern in patterns:
        match = re.fullmatch(pattern, remote.strip(), flags=re.IGNORECASE)
        if match:
            owner, repository = match.groups()
            return f"{owner}/{repository}"
    raise InitError("origin must be an HTTPS or SSH remote hosted on github.com")


def _read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise InitError(f"cannot read valid metadata at {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise InitError(f"metadata at {path} must be a JSON object")
    return value


def _origin(root: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise InitError("could not read the generated repository's git origin") from exc
    return result.stdout.strip()


def _git_root(root: Path) -> Path:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise InitError(
            "initialization requires this checkout to be a Git repository"
        ) from exc
    git_root = Path(result.stdout.strip()).resolve()
    if git_root != root.resolve():
        raise InitError(
            "initialization must run at the Git repository root, not a nested directory"
        )
    return git_root


def _configured_remotes(root: Path) -> list[str]:
    try:
        result = subprocess.run(
            ["git", "remote"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise InitError("could not inspect configured Git remotes") from exc
    return [remote for remote in result.stdout.splitlines() if remote]


def _managed_hashes_match(root: Path, metadata: dict) -> None:
    recorded = metadata.get("managed_files")
    if not isinstance(recorded, dict):
        raise InitError("metadata is missing the managed_files checksum map")
    if set(recorded) != set(MANAGED_FILES):
        raise InitError(
            "metadata managed_files must list exactly the supported template files"
        )
    for relative_path in MANAGED_FILES:
        path = root / relative_path
        try:
            current = path.read_bytes()
        except OSError as exc:
            raise InitError(
                f"managed template file is missing: {relative_path}"
            ) from exc
        digest = hashlib.sha256(current).hexdigest()
        if recorded[relative_path] != digest:
            raise InitError(
                f"{relative_path} differs from the packaged template; "
                "reconcile that edit before initialization"
            )


def build_plan(
    root: Path, name: str, visibility: str, remote: str | None = None
) -> tuple[list[Change], dict]:
    """Validate all preconditions and construct an allowlisted file plan."""
    if not NAME_RE.fullmatch(name) or name in {".", ".."}:
        raise InitError("--name must be a valid GitHub repository name")
    if visibility not in {"public", "private", "local"}:
        raise InitError("--visibility must be public, private, or local")

    metadata_path = root / ".template/metadata.json"
    metadata = _read_json(metadata_path)
    if (
        metadata.get("template") != TEMPLATE_REPOSITORY
        or type(metadata.get("version")) is not int
        or metadata.get("version") != 1
    ):
        raise InitError(
            "this checkout does not contain supported project-template metadata"
        )

    if visibility == "local":
        local_root = _git_root(root)
        remotes = _configured_remotes(local_root)
        if remotes:
            raise InitError(
                "local mode requires a repository with no remotes; configured: "
                + ", ".join(remotes)
            )
        project = f"local:{name}"
    else:
        if remote is None:
            _git_root(root)
        actual_remote = github_repository(
            remote if remote is not None else _origin(root)
        )
        if actual_remote.casefold() == TEMPLATE_REPOSITORY.casefold():
            raise InitError("refusing to initialize the template source repository")
        _, remote_name = actual_remote.split("/", 1)
        if remote_name.casefold() != name.casefold():
            raise InitError(
                f"--name {name!r} does not match origin repository {remote_name!r}"
            )
        project = actual_remote

    if metadata.get("initialized") is True:
        initialized_project = metadata.get("project")
        if (
            not isinstance(initialized_project, str)
            or initialized_project.casefold() != project.casefold()
            or metadata.get("visibility") != visibility
        ):
            raise InitError(
                "this template checkout is already initialized for a different "
                "project or visibility"
            )
        return [], metadata
    if metadata.get("initialized") is not False:
        raise InitError("metadata initialized must be a boolean")

    _managed_hashes_match(root, metadata)
    changes: dict[str, bytes | None] = {}

    if visibility == "local":
        changes[".github/workflows/ci.yml"] = None
        changes["renovate.json"] = None

    readme_path = root / "README.md"
    readme = readme_path.read_bytes()
    marker = b"<!-- template:project-name -->"
    if readme.count(marker) != 1:
        raise InitError(
            "README.md must contain exactly one <!-- template:project-name --> marker"
        )
    if len(re.findall(rb"(?m)^# Project template[ \t]*$", readme)) != 1:
        raise InitError(
            "README.md must contain exactly one '# Project template' heading"
        )
    readme = re.sub(
        rb"(?m)^# Project template[ \t]*$", f"# {name}".encode(), readme, count=1
    )
    readme, marker_lines = re.subn(
        rb"(?m)^<!-- template:project-name -->\r?\n(?:\r?\n)?",
        b"",
        readme,
        count=1,
    )
    if marker_lines != 1:
        raise InitError("README.md must place the project-name marker on its own line")
    start = b"<!-- template:source-only -->"
    end = b"<!-- /template:source-only -->"
    if start in readme or end in readme:
        if readme.count(start) != 1 or readme.count(end) != 1:
            raise InitError("README.md must have one pair of source-only markers")
        before, _, body = readme.partition(start)
        _, closing, after = body.partition(end)
        if not closing:
            raise InitError("README.md source-only markers are out of order")
        tracker = (
            b"[Local work items](docs/work/README.md)"
            if visibility == "local"
            else b"[Issue workflow](docs/issues.md)"
        )
        readme = (
            before
            + b"[Project instructions](AGENTS.md) | "
            + tracker
            + b" | [Development setup](docs/environments.md)"
            + after
        )
    changes["README.md"] = readme

    if visibility == "public":
        for destination, source in PUBLIC_VARIANTS.items():
            try:
                changes[destination] = (root / source).read_bytes()
            except OSError as exc:
                raise InitError(
                    f"required public configuration variant is missing: {source}"
                ) from exc

    updated = dict(metadata)
    updated.update(initialized=True, project=project, visibility=visibility)
    changes[".template/metadata.json"] = (
        json.dumps(updated, indent=2, sort_keys=True) + "\n"
    ).encode()
    if set(changes) - {*MANAGED_FILES, ".template/metadata.json"}:
        raise InitError(
            "internal error: initialization plan contains an unsupported path"
        )
    return [Change(path, content) for path, content in changes.items()], updated


def apply_changes(root: Path, changes: list[Change]) -> None:
    """Stage writes, then apply writes/deletions; restore originals on failure."""
    allowed = {*MANAGED_FILES, ".template/metadata.json"}
    root = root.resolve()
    staged: list[tuple[Path, Path]] = []
    originals: dict[Path, tuple[bytes, int]] = {}
    applied: list[Path] = []
    staged_by_path: dict[Path, Path] = {}
    try:
        for change in changes:
            if change.path not in allowed:
                raise InitError(f"unsafe output path: {change.path}")
            destination = root / change.path
            cursor = root
            for component in Path(change.path).parts:
                cursor = cursor / component
                if cursor.is_symlink():
                    raise InitError(
                        f"refusing to write through a symlink: {change.path}"
                    )
            if not destination.resolve().is_relative_to(root):
                raise InitError(f"unsafe output path: {change.path}")
            if not destination.is_file():
                raise InitError(f"refusing to replace a non-file: {change.path}")
            originals[destination] = (
                destination.read_bytes(),
                stat.S_IMODE(destination.stat().st_mode),
            )
        for change in changes:
            if change.content is None:
                continue
            destination = root / change.path
            temporary = stage_bytes(
                destination, change.content, originals[destination][1]
            )
            staged.append((temporary, destination))
            staged_by_path[destination] = temporary
        try:
            for change in changes:
                destination = root / change.path
                if change.content is None:
                    destination.unlink()
                else:
                    os.replace(staged_by_path[destination], destination)
                applied.append(destination)
        except OSError as cause:
            for destination in reversed(applied):
                original, mode = originals[destination]
                rollback = stage_bytes(destination, original, mode)
                try:
                    os.replace(rollback, destination)
                finally:
                    rollback.unlink(missing_ok=True)
            raise cause
    finally:
        for temporary, _ in staged:
            temporary.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="new GitHub repository name")
    parser.add_argument(
        "--visibility", required=True, choices=("private", "public", "local")
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate and show the plan without changing files",
    )
    parser.add_argument(
        "--apply", action="store_true", help="apply the local initialization plan"
    )
    args = parser.parse_args(argv)
    if args.check and args.apply:
        parser.error("--check and --apply cannot be used together")
    root = Path.cwd()
    try:
        changes, metadata = build_plan(root, args.name, args.visibility)
        if not changes:
            print(
                f"Already initialized: {metadata['project']} "
                f"({metadata['visibility']}); no changes"
            )
            return 0
        # Preserve staged edits even when a restored working copy matches the
        # packaged checksum. A fresh local repository can have no HEAD.
        staged = subprocess.run(
            ["git", "diff", "--cached", "--quiet", "--", *(c.path for c in changes)],
            cwd=root,
        )
        if staged.returncode == 1:
            raise InitError("review staged edits to initialization targets first")
        if staged.returncode:
            raise InitError("could not verify the Git index for initialization")
        if args.apply:
            apply_changes(root, changes)
            print(f"Initialized {metadata['project']} ({metadata['visibility']})")
        else:
            print(
                f"Initialization plan (dry run): {metadata['project']} "
                f"({metadata['visibility']})"
            )
            for change in changes:
                action = "remove" if change.content is None else "update"
                print(f"  {action} {change.path}")
            print("Pass --apply to write these local files.")
        return 0
    except InitError as exc:
        print(f"project-init: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"project-init: file operation failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
