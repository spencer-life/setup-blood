from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.check import check


class RepositoryCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        files = {
            "AGENTS.md": "[Map](docs/agent-map.json)\n",
            "docs/agent-map.json": json.dumps(
                {
                    "version": 1,
                    "routes": [
                        {
                            "id": "test",
                            "trigger": "Test",
                            "scope": "project",
                            "reads": [{"doc": "AGENTS.md"}],
                            "tasks": [],
                        }
                    ],
                }
            ),
            "README.md": "# Project\n",
            "mise.toml": '[tools]\npython = "3.13"\n',
            ".github/workflows/ci.yml": "name: CI\n",
            ".template/ci.public.yml": "name: CI\n",
            "renovate.json": "{}\n",
            ".template/renovate.public.json": '{"extends": []}\n',
            "ruff.toml": "line-length = 88\n",
            ".rumdl.toml": "exclude = []\n",
            "tsconfig.json": (
                '{\n  // TypeScript allows JSONC.\n  "compilerOptions": {},\n}\n'
            ),
        }
        for relative, contents in files.items():
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents, encoding="utf-8")
        metadata = {
            "template": "spencer-life/project-template",
            "version": 1,
            "initialized": False,
            "project": None,
            "visibility": None,
            "managed_files": {
                relative: hashlib.sha256(
                    (self.root / relative).read_bytes()
                ).hexdigest()
                for relative in (
                    "README.md",
                    ".github/workflows/ci.yml",
                    "renovate.json",
                )
            },
        }
        metadata_path = self.root / ".template/metadata.json"
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_valid_minimum_repository_passes(self) -> None:
        self.assertEqual(check(self.root), [])

    def test_portable_workflow_allows_provenance_comment(self) -> None:
        portable = self.root / ".template/ci.public.yml"
        portable.write_text(
            "# Portable baseline derived from reviewed catalog commit.\n"
            + portable.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        self.assertEqual(check(self.root), [])

    def test_portable_workflow_rejects_pin_and_runtime_drift_in_each_job(self) -> None:
        workflow = "name: CI\njobs:\n" + "".join(
            f"  {job}:\n    steps:\n"
            f"      - uses: jdx/mise-action@{'a' * 40} # v5.2.1\n"
            "        with:\n          version: 2026.10.15\n"
            for job in ("core", "security")
        )
        (self.root / ".github/workflows/ci.yml").write_bytes(workflow.encode())
        metadata_path = self.root / ".template/metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata["managed_files"][".github/workflows/ci.yml"] = hashlib.sha256(
            workflow.encode()
        ).hexdigest()
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        portable = self.root / ".template/ci.public.yml"
        portable.write_text(workflow, encoding="utf-8")
        self.assertEqual(check(self.root), [])
        for job in ("core", "security"):
            for before, after in (
                ("a" * 40, "b" * 40),
                ("# v5.2.1", "# v5.1.1"),
                ("version: 2026.10.15", "version: 2026.9.17"),
            ):
                with self.subTest(job=job, field=before):
                    prefix, body = workflow.split(f"  {job}:\n", 1)
                    portable.write_text(
                        prefix + f"  {job}:\n" + body.replace(before, after, 1),
                        encoding="utf-8",
                    )
                    errors = check(self.root)
                    self.assertEqual(len(errors), 1, errors)
                    self.assertIn("portable CI workflow differs", errors[0])

    def test_initialized_projects_allow_custom_workflows(self) -> None:
        metadata_path = self.root / ".template/metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata.update(initialized=True, project="acme/project", visibility="public")
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        (self.root / ".github/workflows/ci.yml").write_text(
            "name: Custom CI\n", encoding="utf-8"
        )
        self.assertEqual(check(self.root), [])

    def test_invalid_toml_and_json_are_reported(self) -> None:
        (self.root / "ruff.toml").write_text("line-length =\n", encoding="utf-8")
        (self.root / ".template/renovate.public.json").write_text(
            "{broken", encoding="utf-8"
        )
        errors = check(self.root)
        self.assertTrue(any("invalid TOML ruff.toml" in error for error in errors))
        self.assertTrue(
            any(
                "invalid JSON .template/renovate.public.json" in error
                for error in errors
            )
        )

    def test_template_metadata_schema_and_hashes_are_checked(self) -> None:
        readme = self.root / "README.md"
        readme.write_text("# Edited before initialization\n", encoding="utf-8")
        errors = check(self.root)
        self.assertTrue(any("checksum differs: README.md" in error for error in errors))

        metadata_path = self.root / ".template/metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata["managed_files"] = {}
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        errors = check(self.root)
        self.assertTrue(
            any("managed_files must list exactly" in error for error in errors)
        )

    def test_initialized_edits_are_not_compared_to_template_hashes(self) -> None:
        metadata_path = self.root / ".template/metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata.update(initialized=True, project="acme/project", visibility="private")
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        (self.root / "README.md").write_text(
            "# Project\nCustomized\n", encoding="utf-8"
        )
        errors = check(self.root)
        self.assertFalse(any("checksum differs" in error for error in errors))

    def test_local_project_accepts_removed_active_configs_and_work_docs(self) -> None:
        metadata_path = self.root / ".template/metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata.update(
            initialized=True, project="local:offline-project", visibility="local"
        )
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        (self.root / ".github/workflows/ci.yml").unlink()
        (self.root / "renovate.json").unlink()
        work_docs = self.root / "docs/work/notes.md"
        work_docs.parent.mkdir(parents=True)
        work_docs.write_text("Project notes.\n", encoding="utf-8")
        self.assertEqual(check(self.root), [])

    def test_local_project_rejects_active_hosted_configs(self) -> None:
        metadata_path = self.root / ".template/metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata.update(
            initialized=True, project="local:offline-project", visibility="local"
        )
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        errors = check(self.root)
        self.assertTrue(
            any("must not retain active hosted config" in error for error in errors)
        )

    def test_non_template_app_configs_are_not_parsed(self) -> None:
        app = self.root / "app/generated"
        app.mkdir(parents=True)
        (app / "bad.toml").write_text("[invalid", encoding="utf-8")
        (self.root / "tsconfig.json").write_text(
            '{\n  // JSONC is supported by TypeScript.\n  "files": [],\n}\n',
            encoding="utf-8",
        )
        self.assertEqual(check(self.root), [])

    def test_committed_local_issue_files_are_rejected(self) -> None:
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        issue = self.root / ".issues/123.md"
        issue.parent.mkdir()
        issue.write_text("local issue", encoding="utf-8")
        subprocess.run(["git", "add", ".issues/123.md"], cwd=self.root, check=True)
        errors = check(self.root)
        self.assertTrue(any("must not be committed" in error for error in errors))

    def test_untracked_local_issue_files_are_allowed(self) -> None:
        issue = self.root / ".issues/123.md"
        issue.parent.mkdir()
        issue.write_text("local issue", encoding="utf-8")
        self.assertEqual(check(self.root), [])


if __name__ == "__main__":
    unittest.main()
