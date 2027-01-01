from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.project_fixture import NON_UI, SOURCE


def python_recipe(document: str, marker: str) -> str:
    text = (SOURCE / document).read_text()
    block = text.split(marker, 1)[1]
    return block.split("\n", 1)[1].split("\nPY\n", 1)[0] + "\n"


class GuidanceRecipeTests(unittest.TestCase):
    def test_design_guides_link_to_installed_skill_files(self):
        overview = SOURCE / "docs/design.md"
        directory = SOURCE / "docs/design"
        if NON_UI and not overview.exists():
            self.assertFalse(list(directory.glob("*.md")))
            return
        self.assertTrue(overview.is_file())
        for guide in [overview, *directory.glob("*.md"), SOURCE / "docs/skills.md"]:
            links = re.findall(
                r"\]\(([^)#]*\.agents/(?:skills|skill-catalog)/[^)#]+)",
                guide.read_text(),
            )
            for link in links:
                with self.subTest(guide=guide.name, link=link):
                    target = (guide.parent / link).resolve()
                    self.assertTrue(
                        any(
                            target.is_relative_to(SOURCE / ".agents" / folder)
                            for folder in ("skills", "skill-catalog")
                        )
                    )
                    self.assertTrue(target.is_file())

    def test_skill_path_recipe_refuses_missing_or_escaping_bodies(self):
        code = python_recipe(
            "docs/skills.md", "mise exec -- python - \"$SKILL_DIR\" <<'PY'"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project"
            root.mkdir()
            skill = root / ".agents/skills/emil-design-eng"
            skill.mkdir(parents=True)
            command = [sys.executable, "-", str(skill)]
            missing = subprocess.run(
                command, input=code, cwd=root, text=True, capture_output=True
            )
            self.assertNotEqual(missing.returncode, 0)
            (skill / "SKILL.md").write_text("# Skill\n")
            local = subprocess.run(
                command, input=code, cwd=root, text=True, capture_output=True
            )
            self.assertEqual(local.returncode, 0)
            outside = Path(directory) / "global"
            outside.mkdir()
            (outside / "SKILL.md").write_text("# Global\n")
            (skill / "agents").symlink_to(outside, target_is_directory=True)
            escaped = subprocess.run(
                command, input=code, cwd=root, text=True, capture_output=True
            )
            self.assertNotEqual(escaped.returncode, 0)
            self.assertIn("escapes project", escaped.stderr)

    def test_checksum_recipe_requires_uninitialized_source_and_actual_bytes(self):
        code = python_recipe(
            "docs/template-maintenance.md", "mise exec -- python - <<'PY'"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".template").mkdir()
            metadata = root / ".template/metadata.json"
            metadata.write_text(
                json.dumps(
                    {"initialized": False, "managed_files": {"README.md": "old"}}
                )
            )
            (root / "README.md").write_bytes(b"changed\n")
            result = subprocess.run(
                [sys.executable, "-"],
                input=code,
                cwd=root,
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0)
            data = json.loads(metadata.read_text())
            self.assertEqual(
                data["managed_files"]["README.md"],
                hashlib.sha256(b"changed\n").hexdigest(),
            )
            data["initialized"] = True
            metadata.write_text(json.dumps(data))
            before = metadata.read_bytes()
            result = subprocess.run(
                [sys.executable, "-"],
                input=code,
                cwd=root,
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(metadata.read_bytes(), before)
