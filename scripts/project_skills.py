"""Place reviewed project specialists based on declared dependencies only."""

from __future__ import annotations

import json
from pathlib import Path

try:
    from scripts.skill_packages import MANIFEST, ROOTS, local_path, validate
except ModuleNotFoundError:
    from skill_packages import MANIFEST, ROOTS, local_path, validate


def read_object(root: Path, name: str) -> dict:
    path = local_path(root, name)
    value = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(value, dict):
        raise ValueError(f"invalid object in {name}")
    return value


def specialists(root: Path) -> dict[str, bool]:
    """Positive stack signals only. Shared and explicit-only guides stay dormant."""
    package = read_object(root, "package.json")
    deps: set[str] = set()
    for key in (
        "dependencies",
        "devDependencies",
        "optionalDependencies",
        "peerDependencies",
    ):
        values = package.get(key, {})
        if not isinstance(values, dict):
            raise ValueError(f"invalid {key} in package.json")
        deps.update(values)
    components = read_object(root, "components.json")
    gsap = bool(deps & {"gsap", "@gsap/react"})
    react = bool(deps & {"react", "@gsap/react"})
    swift = local_path(root, "Package.swift").is_file() or any(
        p.is_dir() and not p.is_symlink() for p in root.glob("*.xcodeproj")
    )
    registries = components.get("registries", {})
    return {
        "animate-expo": bool(deps & {"expo", "react-native"}),
        "ask-sonner": "sonner" in deps,
        "fluid-functionalism": isinstance(registries, dict) and "@fluid" in registries,
        "shadcn": "shadcn" in deps or bool(components),
        "vercel-composition-patterns": react,
        "write-swift": swift,
        "gsap-core": gsap,
        "gsap-performance": gsap,
        "gsap-timeline": gsap,
        "gsap-utils": gsap,
        "gsap-plugins": gsap,
        "gsap-scrolltrigger": gsap,
        "gsap-react": gsap and react,
        "gsap-frameworks": gsap and bool(deps & {"vue", "svelte", "nuxt", "astro"}),
    }


def placements(root: Path, scope: str) -> list[tuple[Path, Path]]:
    """Plan whole-directory moves. Unknown or pruned packages stay untouched."""
    if scope == "undecided":
        return []
    errors = validate(root)
    if errors:
        raise ValueError("; ".join(errors))
    packages = read_object(root, MANIFEST).get("packages", {})
    if not packages:
        return []
    active, catalog = ROOTS
    moves = []
    for name, needed in specialists(root).items():
        if name not in packages:
            continue
        enabled = scope == "ui" and needed
        source, target = (catalog, active) if enabled else (active, catalog)
        src = local_path(root, f"{source}/{name}")
        dst = local_path(root, f"{target}/{name}")
        if src.is_dir():
            moves.append((src, dst))
    return moves
