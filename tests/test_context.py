from __future__ import annotations

import copy
import json
import re
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from scripts.agent_map import adapt, anchors, validate
from scripts.project_adapt import plan

SOURCE = Path(__file__).resolve().parents[1]


class ContextRoutingTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((SOURCE / "docs/agent-map.json").read_text())
        self.route = next(r for r in self.data["routes"] if r["id"] == "context")

    def fixture(self, root):
        """Exercise context routing without requiring unrelated task documents."""
        (root / "docs").mkdir()
        (root / ".template").mkdir()
        (root / "AGENTS.md").write_text((SOURCE / "AGENTS.md").read_text())
        (root / "docs/context.md").write_text((SOURCE / "docs/context.md").read_text())
        (root / "docs/agent-map.json").write_text(
            json.dumps({"version": 1, "routes": [self.route]})
        )
        (root / "mise.toml").write_text("[tasks]\n")
        (root / ".template/metadata.json").write_text(json.dumps({"initialized": True}))

    def test_context_is_project_scoped_without_execution_tasks(self):
        self.assertEqual(self.route["scope"], "project")
        self.assertEqual(self.route["tasks"], [])
        self.assertTrue(all("doc" in read for read in self.route["reads"]))

    def test_resume_and_handoff_reads_are_conditional(self):
        self.assertEqual(
            [r for r in self.route["reads"] if "when" not in r],
            [{"doc": "docs/context.md#start-small"}],
        )
        conditional = {r["doc"]: r["when"] for r in self.route["reads"] if "when" in r}
        self.assertEqual(
            set(conditional),
            {
                "docs/context.md#resume-existing-work",
                "docs/context.md#record-a-handoff",
            },
        )
        self.assertTrue(all(value.strip() for value in conditional.values()))

    def test_context_route_validates_with_only_its_actual_document(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            self.assertEqual(validate(root), [])

    def test_removed_handoff_heading_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            guide = root / "docs/context.md"
            guide.write_text(
                guide.read_text().replace("## Record a handoff", "## Renamed")
            )
            self.assertTrue(
                any(
                    "missing anchor docs/context.md#record-a-handoff" in error
                    for error in validate(root)
                )
            )

    def test_context_survives_all_adaptation_scopes_and_repeated_plans(self):
        for scope in ("undecided", "ui", "established-non-ui"):
            with self.subTest(scope=scope):
                adapted = adapt(copy.deepcopy(self.data), scope)
                route = next(r for r in adapted["routes"] if r["id"] == "context")
                self.assertEqual(route, self.route)
                with tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    self.fixture(root)
                    changes = plan(root, scope)
                    for name, content in changes.items():
                        (root / name).write_text(content)
                    self.assertEqual(validate(root), [])
                    self.assertEqual(plan(root, scope), changes)
                    self.assertIn("(docs/context.md)", changes["AGENTS.md"])

    def test_durable_facts_read_is_conditional_on_project_adaptation(self):
        setup = next(r for r in self.data["routes"] if r["id"] == "setup")
        read = next(
            r
            for r in setup["reads"]
            if r.get("doc") == "docs/context.md#maintain-durable-project-facts"
        )
        self.assertTrue(read["when"].strip())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            data = {"version": 1, "routes": [copy.deepcopy(self.route)]}
            data["routes"][0]["reads"].append(read)
            (root / "docs/agent-map.json").write_text(json.dumps(data))
            self.assertEqual(validate(root), [])

    def test_root_and_local_tracker_link_the_context_guide(self):
        expected = {
            "AGENTS.md": "(docs/context.md)",
            "docs/work/README.md": "(../context.md#record-a-handoff)",
        }
        for name, link in expected.items():
            with self.subTest(path=name):
                self.assertIn(link, (SOURCE / name).read_text())

    def test_pr_template_handoff_link_resolves_from_pr_body(self):
        template = (SOURCE / ".github/pull_request_template.md").read_text()
        match = re.search(r"\[handoff guide\]\(([^)]+)\)", template)
        self.assertIsNotNone(match)
        link = match.group(1)
        self.assertFalse(urlsplit(link).scheme)
        self.assertFalse(urlsplit(link).netloc)
        for repository in ("spencer-life/project-template", "example/renamed-project"):
            with self.subTest(repository=repository):
                # The template is consumed at /pull/N, not in .github/.
                resolved = urlsplit(
                    urljoin(f"https://github.com/{repository}/pull/80", link)
                )
                self.assertEqual(resolved.scheme, "https")
                self.assertEqual(resolved.netloc, "github.com")
                self.assertEqual(
                    resolved.path, f"/{repository}/blob/main/docs/context.md"
                )
                self.assertEqual(resolved.query, "")
                self.assertEqual(resolved.fragment, "record-a-handoff")
                self.assertIn(
                    resolved.fragment, anchors((SOURCE / "docs/context.md").read_text())
                )
