from __future__ import annotations

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import project_adapt
from scripts.agent_map import adapt, validate
from scripts.project_adapt import plan
from tests.project_fixture import (
    INITIALIZED,
    METADATA,
    NON_UI,
    SOURCE,
    initialize_fixture,
    navigation_fixture,
)


class AgentMapTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "project"
        navigation_fixture(self.root)
        self.data = json.loads((self.root / "docs/agent-map.json").read_text())

    def tearDown(self):
        self.temp.cleanup()

    def write(self, data):
        (self.root / "docs/agent-map.json").write_text(json.dumps(data))

    def test_repository_map_valid(self):
        self.assertEqual(validate(self.root), [])

    def test_schema_and_references(self):
        cases = [
            ("schema", lambda d: d.update(version=True)),
            ("duplicate", lambda d: d["routes"].append(copy.deepcopy(d["routes"][0]))),
            (
                "missing doc",
                lambda d: d["routes"][0]["reads"].append({"doc": "docs/missing.md"}),
            ),
            (
                "missing anchor",
                lambda d: d["routes"][0]["reads"].append({"doc": "AGENTS.md#missing"}),
            ),
            ("missing task", lambda d: d["routes"][0]["tasks"].append("missing")),
            (
                "unknown route",
                lambda d: d["routes"][0]["reads"].append({"route": "missing"}),
            ),
            (
                "cyclic",
                lambda d: d["routes"][0]["reads"].append(
                    {"route": "setup", "when": "Even conditional cycles are invalid"}
                ),
            ),
            (
                "invalid path",
                lambda d: d["routes"][0]["reads"].append({"doc": "../escape.md"}),
            ),
            (
                "invalid read/condition",
                lambda d: d["routes"][0]["reads"].append(
                    {"doc": "AGENTS.md", "when": ""}
                ),
            ),
            (
                "invalid read/condition",
                lambda d: d["routes"][0]["reads"].append(
                    {"doc": "AGENTS.md", "when": False}
                ),
            ),
            (
                "invalid read/condition",
                lambda d: d["routes"][0]["reads"].append(
                    {"doc": "AGENTS.md", "required": False}
                ),
            ),
            (
                "invalid read/condition",
                lambda d: d["routes"][0]["reads"].append(
                    {"doc": "AGENTS.md", "route": "skills"}
                ),
            ),
        ]
        for expected, change in cases:
            with self.subTest(expected=expected):
                data = copy.deepcopy(self.data)
                change(data)
                self.write(data)
                self.assertTrue(any(expected in e for e in validate(self.root)))

    def test_unsafe_paths_and_symlink(self):
        outside = Path(self.temp.name) / "outside.md"
        outside.write_text("# Outside")
        (self.root / "docs/escape.md").symlink_to(outside)
        for path in (
            "/tmp/doc.md",
            "https://example.com/a.md",
            "docs/escape.md",
            "docs\\a.md",
        ):
            with self.subTest(path=path):
                data = copy.deepcopy(self.data)
                data["routes"][0]["reads"].append({"doc": path})
                self.write(data)
                self.assertTrue(any("invalid path" in e for e in validate(self.root)))

    def test_required_and_conditional_reads_preserve_order(self):
        data = adapt(self.data, "ui")
        routes = {r["id"]: r for r in data["routes"]}
        if NON_UI:
            self.assertFalse({"motion", "ui", "browser"} & routes.keys())
        else:
            self.assertEqual(
                routes["motion"]["reads"],
                [{"doc": "docs/design/emil-skills.md"}, {"route": "ui"}],
            )
        self.write(data)
        self.assertEqual(validate(self.root), [])
        data["routes"][0]["reads"].append(
            {"doc": "missing.md", "when": "Not currently applicable"}
        )
        self.write(data)
        self.assertTrue(any("missing doc" in e for e in validate(self.root)))

    def test_stack_guidance_stays_conditional_after_adaptation(self):
        for scope in ("undecided", "ui", "established-non-ui"):
            with self.subTest(scope=scope):
                data = adapt(self.data, scope)
                reads = {r["id"]: r["reads"] for r in data["routes"]}
                for route, field, target in (
                    ("setup", "route", "dependencies"),
                    ("dependencies", "doc", "docs/tanstack.md"),
                ):
                    matches = [r for r in reads[route] if r.get(field) == target]
                    self.assertEqual(len(matches), 1, target)
                    self.assertTrue(matches[0].get("when", "").strip(), target)

    def test_generated_adaptation_scopes_and_repeat(self):
        initialize_fixture(self.root)
        original_agents = (self.root / "AGENTS.md").read_text()
        for scope in ("undecided", "ui", "established-non-ui"):
            with self.subTest(scope=scope):
                self.write(self.data)
                (self.root / "AGENTS.md").write_text(original_agents)
                changes = plan(self.root, scope)
                for relative, content in changes.items():
                    (self.root / relative).write_text(content)
                data = json.loads(changes["docs/agent-map.json"])
                ids = {r["id"] for r in data["routes"]}
                self.assertFalse({"create", "maintenance"} & ids)
                self.assertTrue({"environments", "skills", "work", "delivery"} <= ids)
                has_design = not NON_UI and scope != "established-non-ui"
                self.assertEqual("motion" in ids, has_design)
                self.assertEqual("browser" in ids, has_design)
                self.assertEqual(validate(self.root), [])
                self.assertIn("(docs/agent-map.json)", changes["AGENTS.md"])
                self.assertIn("docs/environments.md", changes["AGENTS.md"])
                self.assertIn("docs/skills.md", changes["AGENTS.md"])
                self.assertIn("Use direct tools when sufficient.", changes["AGENTS.md"])
                self.assertIn("executor-owned validation", changes["AGENTS.md"])
                self.assertIn(
                    "Muse covers execution or coverage gaps", changes["AGENTS.md"]
                )
                self.assertIn("auto-merge", changes["AGENTS.md"])
                self.assertIn("user approval", changes["AGENTS.md"])
                self.assertIn("KETA is an optional reviewer", changes["AGENTS.md"])
                self.assertNotIn("docs/new-project.md", changes["AGENTS.md"])
                self.assertEqual(
                    "Agent Browser" in changes["AGENTS.md"],
                    has_design,
                )
                self.assertEqual(
                    ".agents/skill-catalog/animation-playground/SKILL.md"
                    in changes["AGENTS.md"],
                    has_design,
                )
                if scope == "established-non-ui":
                    self.assertNotIn(
                        "docs/design/verification.md", changes["AGENTS.md"]
                    )
                self.assertEqual(plan(self.root, scope), changes)
        if not NON_UI:
            shutil.rmtree(self.root / "docs/design")
            (self.root / "docs/design.md").unlink()
        self.assertEqual(validate(self.root), [])
        for path in (SOURCE / "docs/work").glob("000*.md"):
            text = path.read_text()
            if not INITIALIZED or "Template history:" in text:
                self.assertIn("Template history:", text)
                self.assertNotIn("Status: open", text)

    def test_adaptation_write_failure_restores_both_navigation_files(self):
        changes = {
            "docs/agent-map.json": "new map\n",
            "AGENTS.md": "new instructions\n",
        }
        paths = [self.root / path for path in changes]
        before = {path: path.read_bytes() for path in paths}
        replace = project_adapt.os.replace
        calls = 0

        def fail_second_replace(source, destination):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated second-file write failure")
            replace(source, destination)

        with patch("scripts.project_adapt.os.replace", side_effect=fail_second_replace):
            with self.assertRaisesRegex(OSError, "simulated second-file"):
                project_adapt.apply_changes(self.root, changes)

        self.assertEqual({path: path.read_bytes() for path in paths}, before)
        self.assertEqual(calls, 3)  # first write, failed second write, first rollback
        self.assertEqual(list(self.root.glob(".AGENTS.md.*")), [])
        self.assertEqual(list((self.root / "docs").glob(".agent-map.json.*")), [])

    def test_adaptation_staging_failure_cleans_temporary_files(self):
        changes = {
            "docs/agent-map.json": "new map\n",
            "AGENTS.md": "new instructions\n",
        }
        paths = [self.root / path for path in changes]
        before = {path: path.read_bytes() for path in paths}

        with patch(
            "scripts.project_adapt.os.fsync",
            side_effect=OSError("simulated staging failure"),
        ):
            with self.assertRaisesRegex(OSError, "simulated staging failure"):
                project_adapt.apply_changes(self.root, changes)

        self.assertEqual({path: path.read_bytes() for path in paths}, before)
        self.assertEqual(list(self.root.glob(".AGENTS.md.*")), [])
        self.assertEqual(list((self.root / "docs").glob(".agent-map.json.*")), [])

    def test_adaptation_preserves_file_permissions(self):
        agents = self.root / "AGENTS.md"
        agent_map = self.root / "docs/agent-map.json"
        agents.chmod(0o640)
        agent_map.chmod(0o600)
        original_modes = [path.stat().st_mode & 0o777 for path in (agents, agent_map)]

        project_adapt.apply_changes(
            self.root,
            {"docs/agent-map.json": "new map\n", "AGENTS.md": "new instructions\n"},
        )

        self.assertEqual(
            [path.stat().st_mode & 0o777 for path in (agents, agent_map)],
            original_modes,
        )

    def test_source_cannot_be_adapted(self):
        (self.root / METADATA).write_text(json.dumps({"initialized": False}))
        with self.assertRaisesRegex(ValueError, "initialize"):
            plan(self.root, "ui")

    def test_missing_root_discovery_fails(self):
        (self.root / "AGENTS.md").write_text("# No map")
        self.assertTrue(any("must link" in e for e in validate(self.root)))
