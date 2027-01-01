from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import freshness


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "mise.toml").write_text('min_version = "2026.9.17"\n')
        workflows = self.root / ".github/workflows"
        workflows.mkdir(parents=True)
        (workflows / "ci.yml").write_text("""steps:
  - uses: jdx/mise-action@deadbeef # reviewed
    with:
      version: 2026.9.17
  - run: echo 'not a mise input'
    version: ignored
  - uses: example/workflows/.github/workflows/check.yml@abc123
""")
        self.report = {
            "dependencies": [
                {
                    "id": "mise:python",
                    "selected": "3.12.15",
                    "current_eligible": "3.12.15",
                    "latest": "3.15.0",
                }
            ],
            "errors": [],
            "exit_code": 0,
        }
        self.release = {
            "tag_name": "v2026.10.7",
            "html_url": "https://github.com/jdx/mise/releases/tag/v2026.10.7",
            "published_at": "2026-10-09T00:00:00Z",
            "draft": False,
            "prerelease": False,
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_constrained_pass_never_completes_bootstrap(self):
        with patch.object(freshness, "query", return_value=self.release) as query:
            report = freshness.bootstrap_review(self.root, copy.deepcopy(self.report))
        query.assert_called_once_with(
            ["gh", "api", "repos/jdx/mise/releases/latest"], self.root
        )
        self.assertEqual(report["exit_code"], 1)
        data = report["bootstrap"]
        self.assertEqual(data["status"], "manual-review-required")
        self.assertTrue(data["latest_release_lines"][0]["newer_release_line"])
        self.assertEqual(data["mise_runtime"]["latest_stable"], "2026.10.7")
        self.assertEqual(
            [p["selected"] for p in data["ci_mise_versions"]], ["2026.9.17"]
        )
        self.assertEqual(len(data["workflow_references"]), 2)
        self.assertFalse(data["skills_lock_present"])

    def test_failure_and_nonstable_release_are_incomplete(self):
        for release in ({}, {**self.release, "prerelease": True}):
            with (
                self.subTest(release=release),
                patch.object(freshness, "query", return_value=release),
            ):
                report = freshness.bootstrap_review(
                    self.root, copy.deepcopy(self.report)
                )
                self.assertEqual(report["exit_code"], 2)
        with patch.object(
            freshness, "query", side_effect=freshness.CheckError("no access")
        ):
            self.assertEqual(
                freshness.bootstrap_review(self.root, copy.deepcopy(self.report))[
                    "exit_code"
                ],
                2,
            )

    def test_existing_incomplete_coverage_is_preserved(self):
        report = copy.deepcopy(self.report)
        report.update(exit_code=2, errors=["unsupported application lock"])
        with patch.object(freshness, "query", return_value=self.release):
            result = freshness.bootstrap_review(self.root, report)
        self.assertEqual(result["exit_code"], 2)
        self.assertIn("unsupported application lock", result["errors"])

    def test_portable_workflow_and_inactive_policy_fragment_are_not_activation(self):
        portable = self.root / ".template/ci.public.yml"
        portable.parent.mkdir()
        portable.write_text(
            "steps:\n  - uses: jdx/mise-action@abc\n"
            "    with:\n      version: 2026.9.17\n"
        )
        fragment = self.root / ".template/skills/animate/agents/openai.yaml"
        fragment.parent.mkdir(parents=True)
        fragment.write_text("policy:\n  allow_implicit_invocation: true\n")
        with patch.object(freshness, "query", return_value=self.release):
            data = freshness.bootstrap_review(self.root, copy.deepcopy(self.report))[
                "bootstrap"
            ]
        self.assertEqual(data["copied_skill_paths"], [])
        self.assertFalse(data["workflow_references"][-1]["active"])
        self.assertTrue(data["workflow_references"][0]["active"])
        self.assertEqual(data["status"], "manual-review-required")
