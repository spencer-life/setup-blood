#!/usr/bin/env python3
"""Verify pristine bundled skill trees and notices offline; execute no skill code."""

from __future__ import annotations

import hashlib
import json
import re
import stat
import sys
from datetime import date
from pathlib import Path, PurePosixPath

MANIFEST = ".agents/skill-sources.json"
HEX = re.compile(r"[0-9a-f]{40}")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def object_id(kind: str, content: bytes) -> str:
    return hashlib.sha1(f"{kind} {len(content)}\0".encode() + content).hexdigest()


def safe_path(value: object) -> bool:
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        return False
    path = PurePosixPath(value)
    return (
        not path.is_absolute()
        and ".." not in path.parts
        and "." != value
        and str(path) == value
    )


def local_path(root: Path, relative: str) -> Path:
    """Reject every symlink component, including links within the checkout."""
    if not safe_path(relative):
        raise ValueError(f"unsafe path: {relative}")
    path = root
    for part in PurePosixPath(relative).parts:
        path /= part
        if path.is_symlink():
            raise ValueError(f"symlink is not a pristine source file: {relative}")
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"path escapes checkout: {relative}")
    return path


def directory_id(directory: Path) -> tuple[str, int]:
    """Compute the upstream Git tree identity from actual bytes and POSIX modes."""
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f"missing or symlinked skill directory: {directory.name}")
    entries: list[tuple[bytes, bytes, int]] = []
    for path in directory.iterdir():
        mode = path.lstat().st_mode
        if stat.S_ISDIR(mode):
            digest, count = directory_id(path)
            if count == 0:  # Git cannot represent empty directories.
                continue
            git_mode = "40000"
            sort_key = path.name.encode() + b"/"
        elif stat.S_ISREG(mode):
            digest = object_id("blob", path.read_bytes())
            count = 1
            git_mode = "100755" if mode & 0o111 else "100644"
            sort_key = path.name.encode()
        else:
            raise ValueError(f"symlink or special file in skill: {path.name}")
        entry = f"{git_mode} {path.name}\0".encode() + bytes.fromhex(digest)
        entries.append((sort_key, entry, count))
    entries.sort(key=lambda entry: entry[0])
    return (
        object_id("tree", b"".join(entry[1] for entry in entries)),
        sum(entry[2] for entry in entries),
    )


ROOTS = (".agents/skills", ".agents/skill-catalog")


def package_path(root: Path, name: str) -> Path:
    """Resolve a whole package by name and refuse duplicate providers."""
    active, catalog = [local_path(root, f"{base}/{name}") for base in ROOTS]
    if active.exists() and catalog.exists():
        raise ValueError(f"duplicate project skill: {name}")
    return catalog if catalog.exists() else active


def validate(root: Path) -> list[str]:
    """Classify every installed skill and verify all pinned upstream packages."""
    errors: list[str] = []
    try:
        manifest = local_path(root, MANIFEST)
        if not manifest.exists():
            if any(local_path(root, base).exists() for base in ROOTS):
                return ["skill packages: missing source manifest"]
            return []  # A minimal fixture/project may have no bundled skills.
        data = json.loads(manifest.read_text(encoding="utf-8"))
        if (
            not isinstance(data, dict)
            or set(data)
            != {"version", "reviewed_on", "sources", "packages", "project_owned"}
            or type(data["version"]) is not int
            or data["version"] != 1
            or not isinstance(data["reviewed_on"], str)
            or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", data["reviewed_on"])
            or not isinstance(data["sources"], dict)
            or not isinstance(data["packages"], dict)
            or not isinstance(data["project_owned"], list)
        ):
            raise ValueError("invalid version 1 source manifest")
        date.fromisoformat(data["reviewed_on"])
        project_owned = data["project_owned"]
        if (
            any(
                not isinstance(name, str) or not NAME.fullmatch(name)
                for name in project_owned
            )
            or len(set(project_owned)) != len(project_owned)
            or set(project_owned) & data["packages"].keys()
        ):
            raise ValueError("invalid or overlapping project-owned skill list")
        classified = set(data["packages"]) | set(project_owned)
        for base in ROOTS:
            skills = local_path(root, base)
            if not skills.exists():
                continue
            for directory in sorted(skills.iterdir()):
                if directory.is_symlink() or not directory.is_dir():
                    errors.append(
                        f"skill packages: not a skill directory: {directory.name}"
                    )
                elif directory.name not in classified:
                    errors.append(
                        "skill packages: unclassified skill directory: "
                        f"{directory.name}"
                    )
        for name in project_owned:
            directory = package_path(root, name)
            if not directory.is_dir():
                errors.append(
                    f"skill packages: missing project-owned skill directory: {name}"
                )
        for key, source in data["sources"].items():
            if (
                not NAME.fullmatch(key)
                or not isinstance(source, dict)
                or set(source)
                - {"repository", "revision", "notices", "license_declaration"}
                or not isinstance(source.get("repository"), str)
                or not re.fullmatch(r"[\w.-]+/[\w.-]+", source["repository"])
                or not isinstance(source.get("revision"), str)
                or not HEX.fullmatch(source["revision"])
                or not isinstance(source.get("notices"), dict)
                or (
                    "license_declaration" in source
                    and (
                        not isinstance(source["license_declaration"], str)
                        or not source["license_declaration"].strip()
                    )
                )
            ):
                raise ValueError(f"invalid source record: {key}")
            if not source["notices"] and not source.get("license_declaration"):
                raise ValueError(f"missing license evidence: {key}")
            for name, notice in source["notices"].items():
                if (
                    not safe_path(name)
                    or not isinstance(notice, dict)
                    or set(notice) != {"upstream_path", "blob"}
                    or not safe_path(notice["upstream_path"])
                    or not isinstance(notice["blob"], str)
                    or not HEX.fullmatch(notice["blob"])
                ):
                    raise ValueError(f"invalid license/notice record: {key}")
                path = local_path(root, f".agents/skill-notices/{key}/{name}")
                if object_id("blob", path.read_bytes()) != notice["blob"]:
                    errors.append(f"skill packages: changed notice {key}/{name}")
        for name, package in data["packages"].items():
            if (
                not NAME.fullmatch(name)
                or not isinstance(package, dict)
                or set(package) != {"source", "path", "tree", "files"}
                or not isinstance(package["source"], str)
                or package["source"] not in data["sources"]
                or not safe_path(package["path"])
                or not isinstance(package["tree"], str)
                or not HEX.fullmatch(package["tree"])
                or type(package["files"]) is not int
                or package["files"] < 1
            ):
                raise ValueError(f"invalid package record: {name}")
            directory = package_path(root, name)
            digest, count = directory_id(directory)
            if digest != package["tree"] or count != package["files"]:
                errors.append(f"skill packages: upstream tree differs for {name}")
            body = (directory / "SKILL.md").read_text(encoding="utf-8")
            if not body.startswith("---\n") or "\n---" not in body[4:]:
                errors.append(f"skill packages: missing front matter for {name}")
            else:
                header = body.split("\n---", 1)[0]
                if not re.search(rf"^name:\s*{re.escape(name)}\s*$", header, re.M):
                    errors.append(f"skill packages: name mismatch for {name}")
                if not re.search(r"^description:\s*\S", header, re.M):
                    errors.append(f"skill packages: missing description for {name}")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        errors.append(f"skill packages: {exc}")
    return errors


def main() -> int:
    errors = validate(Path.cwd())
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Bundled skill trees and license notices match the pinned upstream sources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
