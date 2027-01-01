#!/usr/bin/env python3
"""Check the language-neutral template's core config and tracked artifacts."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

REQUIRED = (
    "AGENTS.md",
    "README.md",
    "mise.toml",
    ".template/metadata.json",
    ".template/ci.public.yml",
    ".template/renovate.public.json",
    "ruff.toml",
    ".rumdl.toml",
)
TOML_CONFIGS = ("mise.toml", "ruff.toml", ".rumdl.toml")
JSON_CONFIGS = (
    ".template/metadata.json",
    ".template/renovate.public.json",
)
ACTIVE_CONFIGS = (".github/workflows/ci.yml", "renovate.json")
NAME_PATTERN = r"[A-Za-z0-9](?:[A-Za-z0-9._-]{0,98}[A-Za-z0-9])?"
MANAGED_FILES = (
    "README.md",
    ".github/workflows/ci.yml",
    "renovate.json",
)


def _check_metadata(root: Path) -> list[str]:
    path = root / ".template/metadata.json"
    if not path.is_file():
        return []
    try:
        metadata = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return []  # The JSON parser reports the underlying error.
    if not isinstance(metadata, dict):
        return [".template/metadata.json: metadata must be a JSON object"]

    errors: list[str] = []
    if metadata.get("template") != "spencer-life/project-template":
        errors.append(
            ".template/metadata.json: template must be spencer-life/project-template"
        )
    if type(metadata.get("version")) is not int or metadata["version"] != 1:
        errors.append(".template/metadata.json: version must be 1")
    initialized = metadata.get("initialized")
    if type(initialized) is not bool:
        errors.append(".template/metadata.json: initialized must be a boolean")
    project = metadata.get("project")
    visibility = metadata.get("visibility")
    if initialized is False and (project is not None or visibility is not None):
        errors.append(
            ".template/metadata.json: uninitialized template must have null "
            "project and visibility"
        )
    if initialized is True:
        if visibility == "local":
            if not isinstance(project, str) or not re.fullmatch(
                rf"local:{NAME_PATTERN}", project
            ):
                errors.append(
                    ".template/metadata.json: local projects require project "
                    "'local:<name>'"
                )
        elif visibility in {"public", "private"}:
            if not isinstance(project, str) or not re.fullmatch(
                rf"[^/]+/{NAME_PATTERN}", project
            ):
                errors.append(
                    ".template/metadata.json: hosted projects require an "
                    "owner/repository name"
                )
        else:
            errors.append(
                ".template/metadata.json: visibility must be local, public, or private"
            )

    hashes = metadata.get("managed_files")
    if not isinstance(hashes, dict) or set(hashes) != set(MANAGED_FILES):
        errors.append(
            ".template/metadata.json: managed_files must list exactly the "
            "supported template files"
        )
    elif any(
        not isinstance(hashes[name], str)
        or not re.fullmatch(r"[0-9a-f]{64}", hashes[name])
        for name in MANAGED_FILES
    ):
        errors.append(
            ".template/metadata.json: managed_files values must be lowercase "
            "SHA-256 hashes"
        )
    elif initialized is False:
        for relative in MANAGED_FILES:
            try:
                digest = hashlib.sha256((root / relative).read_bytes()).hexdigest()
            except OSError:
                errors.append(
                    f".template/metadata.json: managed file is missing: {relative}"
                )
                continue
            if hashes[relative] != digest:
                errors.append(
                    ".template/metadata.json: managed file checksum differs: "
                    f"{relative}"
                )
    return errors


def _check_template_workflow(root: Path, metadata: dict | None) -> list[str]:
    if metadata is None or metadata.get("initialized") is not False:
        return []
    active_path = root / ".github/workflows/ci.yml"
    portable_path = root / ".template/ci.public.yml"
    if not active_path.is_file() or not portable_path.is_file():
        return []  # Required-file checks report missing workflows.
    try:
        active = active_path.read_text(encoding="utf-8")
        portable = portable_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return [f"could not compare template CI workflows: {exc}"]
    if portable.startswith("# Portable baseline derived from "):
        portable = portable.partition("\n")[2]
    if active != portable:
        return [
            ".template/ci.public.yml: portable CI workflow differs from active CI; "
            "keep uninitialized template defaults in sync"
        ]
    return []


def check(root: Path) -> list[str]:
    errors: list[str] = []
    metadata: dict | None = None
    metadata_path = root / ".template/metadata.json"
    if metadata_path.is_file():
        try:
            value = json.loads(metadata_path.read_text(encoding="utf-8"))
            if isinstance(value, dict):
                metadata = value
        except (OSError, UnicodeError, json.JSONDecodeError):
            pass  # The JSON parser below reports the underlying error.

    is_local = (
        metadata is not None
        and metadata.get("initialized") is True
        and metadata.get("visibility") == "local"
    )
    required = REQUIRED if is_local else (*REQUIRED, *ACTIVE_CONFIGS)
    for relative in required:
        if not (root / relative).is_file():
            errors.append(f"required file is missing: {relative}")
    if is_local:
        for relative in ACTIVE_CONFIGS:
            path = root / relative
            if path.exists() or path.is_symlink():
                errors.append(
                    f"local projects must not retain active hosted config: {relative}"
                )

    for relative in TOML_CONFIGS:
        path = root / relative
        if not path.is_file():
            continue
        try:
            tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"invalid TOML {path.relative_to(root).as_posix()}: {exc}")

    json_configs = JSON_CONFIGS if is_local else (*JSON_CONFIGS, "renovate.json")
    for relative in json_configs:
        path = root / relative
        if not path.is_file():
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f"invalid JSON {path.relative_to(root).as_posix()}: {exc}")

    errors.extend(_check_metadata(root))
    errors.extend(_check_template_workflow(root, metadata))

    try:
        from scripts.agent_map import validate
    except ModuleNotFoundError:
        from agent_map import validate

    errors.extend(validate(root))

    try:
        from scripts.skill_packages import validate as validate_skills
    except ModuleNotFoundError:
        from skill_packages import validate as validate_skills

    errors.extend(validate_skills(root))

    try:
        result = subprocess.run(
            [
                "git",
                "ls-files",
                "--",
                ".issues",
                ".issues/**",
                ".env",
                ".env.*",
                "!.env.example",
            ],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        result = None
    if result is not None:
        tracked = [line for line in result.stdout.splitlines() if line]
        if tracked:
            errors.append(
                "local issues or environment files must not be committed: "
                f"{', '.join(tracked)}"
            )
    return errors


def main() -> int:
    errors = check(Path.cwd())
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("Core repository files and TOML/JSON configuration are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
