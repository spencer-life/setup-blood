"""Real pinned-scanner regressions, run by the repository security tasks."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.secret_scope import scan_secrets

SOURCE = Path(__file__).resolve().parents[1]


class SecretScopeRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        config = tomllib.loads((SOURCE / "mise.toml").read_text())
        pinned = config["tasks"]["security:pr"]["tools"]["aqua:gitleaks/gitleaks"]
        if (
            subprocess.check_output(["gitleaks", "version"], text=True).strip()
            != pinned
        ):
            raise RuntimeError("run these regressions through a pinned security task")

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.fake = hashlib.sha256(b"synthetic PR scope regression value").hexdigest()
        self.git("init", "-q", "-b", "main")
        shutil.copyfile(SOURCE / ".gitleaks.toml", self.root / ".gitleaks.toml")
        self.base = self.commit({"README.md": "base\n"})
        self.git("checkout", "-qb", "feature")

    def git(self, *args: str) -> str:
        return subprocess.check_output(
            [
                "git",
                "-c",
                "user.name=Scope regression",
                "-c",
                "user.email=scope@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "-c",
                "core.hooksPath=/dev/null",
                *args,
            ],
            cwd=self.root,
            text=True,
            stderr=subprocess.PIPE,
        ).strip()

    def write(self, files: dict[str, str | None]) -> None:
        for name, content in files.items():
            path = self.root / name
            if content is None:
                path.unlink()
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
        self.git("add", "-A")

    def commit(self, files: dict[str, str | None]) -> str:
        self.write(files)
        self.git("commit", "-qm", "fixture change")
        return self.git("rev-parse", "HEAD")

    def integration(self, *, files: dict[str, str] | None = None, fork=False) -> None:
        self.head = self.git("rev-parse", "HEAD")
        if files:
            self.write(files)
        tree = self.git("write-tree")
        self.merge = self.git(
            "commit-tree",
            tree,
            "-p",
            self.base,
            "-p",
            self.head,
            "-m",
            "synthetic integration",
        )
        self.git("checkout", "-q", "--detach", "-f", self.merge)
        self.git("update-ref", "refs/remotes/origin/main", self.base)
        self.event = {
            "number": 7,
            "pull_request": {
                "base": {
                    "sha": self.base,
                    "ref": "main",
                    "repo": {"full_name": "example/project"},
                },
                "head": {
                    "sha": self.head,
                    "repo": {
                        "full_name": "fork/project" if fork else "example/project"
                    },
                },
            },
        }
        self.event_path = self.root / "event.json"
        self.event_path.write_text(json.dumps(self.event))
        self.environ = dict(
            os.environ,
            GITHUB_EVENT_NAME="pull_request",
            GITHUB_REPOSITORY="example/project",
            GITHUB_REF="refs/pull/7/merge",
            GITHUB_SHA=self.merge,
            GITHUB_EVENT_PATH=str(self.event_path),
        )

    def scan(self, *, pull_request=True) -> subprocess.CompletedProcess:
        command = [sys.executable, str(SOURCE / "scripts/secret_scope.py")]
        if pull_request:
            command.append("--pull-request")
        result = subprocess.run(
            command, cwd=self.root, env=self.environ, text=True, capture_output=True
        )
        # Never include scanner diagnostics in a failed assertion before redaction.
        self.assertFalse(self.fake in result.stdout + result.stderr)
        return result

    def assert_detected(self, result: subprocess.CompletedProcess) -> None:
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("generic-api-key", result.stdout + result.stderr)
        self.assertIn("REDACTED", result.stdout + result.stderr)

    def test_added_then_deleted_secret_is_detected(self) -> None:
        self.commit({"fixture.txt": f'api_key = "{self.fake}"\n'})
        self.commit({"fixture.txt": None})
        self.integration()
        self.assert_detected(self.scan())

    def test_unrelated_branch_is_excluded_but_full_scan_still_detects_it(self) -> None:
        self.git("checkout", "-qb", "unrelated", self.base)
        self.commit({"unrelated.txt": f'api_key = "{self.fake}"\n'})
        self.git("checkout", "-q", "feature")
        self.commit({"feature.txt": "clean PR\n"})
        self.integration()
        result = self.scan()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_detected(self.scan(pull_request=False))

    def test_integration_created_secret_is_detected(self) -> None:
        self.commit({"feature.txt": "clean PR\n"})
        self.integration(files={"resolution.txt": f'api_key = "{self.fake}"\n'})
        self.assert_detected(self.scan())

    def test_introduced_merge_secret_deleted_before_head_is_detected(self) -> None:
        first = self.commit({"feature.txt": "clean PR\n"})
        self.git("checkout", "-qb", "side", self.base)
        side = self.commit({"side.txt": "clean side\n"})
        self.git("checkout", "-q", "feature")
        self.write({"resolution.txt": f'api_key = "{self.fake}"\n'})
        merge = self.git(
            "commit-tree",
            self.git("write-tree"),
            "-p",
            first,
            "-p",
            side,
            "-m",
            "introduced merge resolution",
        )
        self.git("reset", "--hard", merge)
        self.commit({"resolution.txt": None})
        self.integration()
        self.assert_detected(self.scan())

    def test_fork_head_is_verified_through_integration_parents(self) -> None:
        self.commit({"feature.txt": "fork contribution\n"})
        self.integration(fork=True)
        result = self.scan()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_target_move_during_scanning_fails_closed(self) -> None:
        self.commit({"feature.txt": "clean PR\n"})
        self.integration()
        original_run = subprocess.run
        scans = []

        def move_target(command, *args, **kwargs):
            if command[0] == "gitleaks":
                kwargs.update(capture_output=True, text=True)
            result = original_run(command, *args, **kwargs)
            if command[0] == "gitleaks":
                self.assertFalse(self.fake in result.stdout + result.stderr)
                scans.append(result)
                self.git("update-ref", "refs/remotes/origin/main", self.head)
            return result

        with patch.dict(os.environ, self.environ, clear=True):
            with patch("scripts.secret_scope.subprocess.run", side_effect=move_target):
                with self.assertRaisesRegex(ValueError, "target moved"):
                    scan_secrets(self.root, pull_request=True)
        self.assertEqual(len(scans), 2)

    def test_invalid_missing_stale_and_shallow_bounds_fail_closed(self) -> None:
        self.commit({"feature.txt": "clean PR\n"})
        self.integration()
        original_event, original_env = copy.deepcopy(self.event), dict(self.environ)
        for case in (
            "invalid",
            "missing",
            "parents",
            "checkout",
            "target",
            "shallow",
            "event",
        ):
            with self.subTest(case=case):
                self.event = copy.deepcopy(original_event)
                self.environ = dict(original_env)
                if case == "invalid":
                    self.event["pull_request"]["head"]["sha"] = "--all"
                elif case == "missing":
                    self.event["pull_request"]["head"]["sha"] = "f" * 40
                elif case == "parents":
                    self.event["pull_request"]["head"]["sha"] = self.base
                elif case == "checkout":
                    self.environ["GITHUB_SHA"] = self.head
                elif case == "target":
                    self.git("update-ref", "refs/remotes/origin/main", self.head)
                elif case == "shallow":
                    (self.root / ".git/shallow").write_text(self.base + "\n")
                else:
                    self.environ["GITHUB_EVENT_PATH"] = str(self.root / "missing.json")
                self.event_path.write_text(json.dumps(self.event))
                result = self.scan()
                self.assertNotEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("commits scanned", result.stdout + result.stderr)
                (self.root / ".git/shallow").unlink(missing_ok=True)
                self.git("update-ref", "refs/remotes/origin/main", self.base)


if __name__ == "__main__":
    unittest.main()
