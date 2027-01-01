from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class WorkflowCredentialTests(unittest.TestCase):
    def test_security_mise_tasks_receive_no_github_token(self):
        metadata = json.loads((ROOT / ".template/metadata.json").read_text())
        active = ROOT / ".github/workflows/ci.yml"
        workflows = [ROOT / ".template/ci.public.yml"]
        if metadata["initialized"] is True and metadata["visibility"] == "local":
            self.assertFalse(active.exists() or active.is_symlink())
        else:
            workflows.append(active)
        for workflow in workflows:
            with self.subTest(workflow=workflow.name):
                content = workflow.read_text()
                self.assertIn("run: mise run security:secrets", content)
                self.assertIn(
                    "if: github.event_name == 'pull_request'\n"
                    "        run: mise run security:pr",
                    content,
                )
                self.assertIn(
                    "if: github.event_name != 'pull_request'\n"
                    "        run: mise run security:secrets",
                    content,
                )
                self.assertIn("run: mise run security:workflows", content)
                self.assertNotIn("MISE_GITHUB_TOKEN", content)
                self.assertNotIn("github.token", content)

    def test_environment_guidance_describes_tokenless_tool_installation(self):
        guidance = " ".join((ROOT / "docs/environments.md").read_text().split())
        self.assertIn("public unauthenticated release", guidance)
        self.assertIn("do not pass a GitHub token to `mise run security:*`", guidance)
        self.assertIn("If a public release request is rate-limited", guidance)
        self.assertNotIn("security steps that install scoped tools receive", guidance)
