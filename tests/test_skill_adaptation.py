"""Only stack-specific specialists should enter discovery on project adaptation."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.project_adapt import apply_adaptation
from scripts.project_skills import placements, specialists
from scripts.skill_packages import MANIFEST, package_path, validate
from tests.project_fixture import INITIALIZED, SOURCE


class SkillAdaptationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_disjoint_stacks_and_implicit_specialists(self):
        self.assertFalse(any(specialists(self.root).values()))
        package = self.root / "package.json"
        package.write_text('{"dependencies":{"react":"*","sonner":"*","gsap":"*"}}')
        wanted = {k for k, v in specialists(self.root).items() if v}
        self.assertIn("gsap-react", wanted)
        self.assertIn("ask-sonner", wanted)
        self.assertNotIn("gsap-frameworks", wanted)
        self.assertNotIn("agent-browser", wanted)
        self.assertNotIn("animate-expo", wanted)
        self.assertNotIn("modern-web-guidance", wanted)
        self.assertNotIn("vercel-react-best-practices", wanted)
        package.write_text('{"dependencies":{"expo":"*"}}')
        (self.root / "Package.swift").touch()
        self.assertEqual(
            {k for k, v in specialists(self.root).items() if v},
            {"animate-expo", "write-swift"},
        )
        (self.root / "components.json").write_text('{"registries":{"@fluid":"url"}}')
        self.assertTrue(specialists(self.root)["shadcn"])
        self.assertTrue(specialists(self.root)["fluid-functionalism"])
        packages = json.loads((SOURCE / MANIFEST).read_text())["packages"]
        for name in specialists(self.root).keys() & packages.keys():
            guide = (package_path(SOURCE, name) / "SKILL.md").read_text()
            self.assertNotIn("disable-model-invocation: true", guide)

    def test_stack_signals_cannot_be_symlinks(self):
        (self.root / "package.json").symlink_to(self.root / "other.json")
        with self.assertRaisesRegex(ValueError, "symlink"):
            specialists(self.root)

    def fixture(self):
        info = json.loads((SOURCE / MANIFEST).read_text())
        if INITIALIZED and "ask-sonner" not in info["packages"]:
            self.skipTest("Sonner was pruned from this generated project")
        source = package_path(SOURCE, "ask-sonner")
        target = self.root / ".agents/skill-catalog/ask-sonner"
        shutil.copytree(source, target)
        shutil.copytree(
            SOURCE / ".agents/skill-notices", self.root / ".agents/skill-notices"
        )
        info["packages"] = {"ask-sonner": info["packages"]["ask-sonner"]}
        info["project_owned"] = []
        (self.root / MANIFEST).write_text(json.dumps(info))
        (self.root / "package.json").write_text('{"dependencies":{"sonner":"*"}}')
        return target

    def test_reversible_idempotent_selection_and_no_duplicate(self):
        fallback = self.fixture()
        active = self.root / ".agents/skills/ask-sonner"
        self.assertEqual(placements(self.root, "undecided"), [])
        moves = placements(self.root, "ui")
        self.assertEqual(moves, [(fallback, active)])
        self.assertFalse(active.exists())
        apply_adaptation(self.root, {}, moves)
        self.assertFalse(fallback.exists())
        self.assertEqual(validate(self.root), [])
        self.assertEqual(placements(self.root, "ui"), [])
        apply_adaptation(self.root, {}, placements(self.root, "established-non-ui"))
        self.assertEqual(validate(self.root), [])
        self.assertFalse(active.exists())
        shutil.copytree(fallback, active)
        with self.assertRaisesRegex(ValueError, "duplicate project skill"):
            placements(self.root, "ui")

    def test_navigation_failure_rolls_back_skill_move(self):
        fallback = self.fixture()
        with patch("scripts.project_adapt.apply_changes", side_effect=OSError):
            with self.assertRaises(OSError):
                apply_adaptation(self.root, {}, placements(self.root, "ui"))
        self.assertTrue(fallback.is_dir())
        self.assertEqual(validate(self.root), [])
