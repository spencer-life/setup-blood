from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import call, patch

from scripts.security import main, run_security

FULL_SCAN = [
    "gitleaks",
    "git",
    "--redact",
    "--no-banner",
    "--verbose",
    "--log-opts=--full-history --all --diff-merges=first-parent",
    ".",
]
REGRESSIONS = [
    sys.executable,
    "-m",
    "unittest",
    "discover",
    "-s",
    "tests",
    "-p",
    "secret_scope_regression.py",
    "-v",
]

GITLEAKS_REGRESSION = [
    sys.executable,
    "-m",
    "unittest",
    "discover",
    "-s",
    "tests",
    "-p",
    "gitleaks_regression.py",
    "-v",
]


class SecurityRunnerTests(unittest.TestCase):
    def setUp(self) -> None:
        pyflakes = patch(
            "scripts.security.shutil.which", return_value="/tools/pyflakes"
        )
        pyflakes.start()
        self.addCleanup(pyflakes.stop)
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / ".github/workflows/nested").mkdir(parents=True)
        (self.root / ".github/workflows/z.yml").write_text("name: z\n")
        (self.root / ".github/workflows/nested/a.yaml").write_text("name: a\n")
        (self.root / ".github/workflows/ignored.txt").write_text("not yaml\n")
        public = self.root / ".template/ci.public.yml"
        public.parent.mkdir()
        public.write_text("name: portable\n")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_audits_every_workflow_and_the_portable_workflow(self) -> None:
        with patch("scripts.security.subprocess.run") as runner:
            run_security(self.root)

        files = [
            ".github/workflows/nested/a.yaml",
            ".github/workflows/z.yml",
            ".template/ci.public.yml",
        ]
        self.assertEqual(
            runner.call_args_list,
            [
                call(
                    ["actionlint", "-pyflakes=/tools/pyflakes", *files],
                    cwd=self.root,
                    check=True,
                ),
                call(
                    ["zizmor", "--offline", "--no-progress", *files],
                    cwd=self.root,
                    check=True,
                ),
                call(
                    FULL_SCAN,
                    cwd=self.root,
                    check=True,
                ),
                call(REGRESSIONS, cwd=self.root, check=True),
                call(GITLEAKS_REGRESSION, cwd=self.root, check=True),
            ],
        )

    def test_only_exact_upstream_algorithm_and_path_are_allowlisted(self) -> None:
        source = Path(__file__).resolve().parents[1]
        relative = (
            ".agents/skill-catalog/modern-web-guidance/guides/security/"
            "client-side-encryption.md"
        )
        config = tomllib.loads((source / ".gitleaks.toml").read_text())
        self.assertEqual(set(config), {"extend", "allowlists"})
        self.assertEqual(config["extend"], {"useDefault": True})
        self.assertEqual(len(config["allowlists"]), 1)
        allowlist = dict(config["allowlists"][0])
        self.assertTrue(allowlist.pop("description"))
        self.assertEqual(
            allowlist,
            {
                "targetRules": ["generic-api-key"],
                "condition": "AND",
                "regexTarget": "secret",
                "paths": [
                    r"^\.agents/(skills|skill-catalog)/modern-web-guidance/"
                    r"guides/security/"
                    r"client-side-encryption\.md$"
                ],
                "regexes": ["^MLKEM768-X25519$"],
            },
        )
        ignore = source / ".gitleaksignore"
        entries = ignore.read_text().splitlines() if ignore.exists() else []
        for line in (187, 201):
            self.assertNotIn(
                f"3b98584e8e441d25e3a3bfb38fd2147d13f3e585:"
                f"{relative}:generic-api-key:{line}",
                entries,
            )
        content = (source / relative).read_bytes()
        digest = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
        self.assertEqual(digest, "3d359ae33fc1ff22fec9faf7156f1f882eab7721")
        for line in (187, 201):
            self.assertIn(b"'MLKEM768-X25519'", content.splitlines()[line - 1])

    def test_tool_failure_stops_and_propagates(self) -> None:
        failure = subprocess.CalledProcessError(9, ["zizmor"])
        with patch(
            "scripts.security.subprocess.run",
            side_effect=[None, failure],
        ) as runner:
            with self.assertRaises(subprocess.CalledProcessError) as caught:
                run_security(self.root)
        self.assertIs(caught.exception, failure)
        self.assertEqual(runner.call_count, 2)

    def test_missing_pyflakes_fails_before_workflow_checks_can_pass(self) -> None:
        with patch("scripts.security.shutil.which", return_value=None):
            with patch("scripts.security.subprocess.run") as runner:
                with self.assertRaisesRegex(FileNotFoundError, "Pyflakes is required"):
                    run_security(self.root, workflows=True, secrets=False)
        runner.assert_not_called()

    def test_workflows_only_skips_secret_scan(self) -> None:
        with patch("scripts.security.subprocess.run") as runner:
            run_security(self.root, workflows=True, secrets=False)

        self.assertEqual(runner.call_count, 2)
        self.assertEqual(runner.call_args_list[0].args[0][0], "actionlint")
        self.assertEqual(runner.call_args_list[1].args[0][0], "zizmor")

    def test_workflows_only_audit_failure_propagates(self) -> None:
        failure = subprocess.CalledProcessError(7, ["actionlint"])
        with patch("scripts.security.subprocess.run", side_effect=failure) as runner:
            with self.assertRaises(subprocess.CalledProcessError) as caught:
                run_security(self.root, workflows=True, secrets=False)
        self.assertIs(caught.exception, failure)
        runner.assert_called_once()

    def test_secrets_only_skips_workflow_validation(self) -> None:
        with patch("scripts.security.workflow_files") as workflow_files:
            with patch("scripts.security.subprocess.run") as runner:
                run_security(self.root, workflows=False, secrets=True)

        workflow_files.assert_not_called()
        self.assertEqual(
            runner.call_args_list,
            [
                call(FULL_SCAN, cwd=self.root, check=True),
                call(REGRESSIONS, cwd=self.root, check=True),
                call(GITLEAKS_REGRESSION, cwd=self.root, check=True),
            ],
        )

    def test_exception_regression_failure_propagates(self) -> None:
        failure = subprocess.CalledProcessError(1, GITLEAKS_REGRESSION)
        with patch(
            "scripts.security.subprocess.run", side_effect=[None, None, failure]
        ):
            with self.assertRaises(subprocess.CalledProcessError) as caught:
                run_security(self.root, workflows=False, secrets=True)
        self.assertIs(caught.exception, failure)

    def test_pr_mode_delegates_scope_without_an_extra_full_history_scan(self) -> None:
        with patch("scripts.security.scan_secrets") as scanner:
            with patch("scripts.security.subprocess.run") as runner:
                run_security(
                    self.root, workflows=False, secrets=True, pull_request=True
                )
        scanner.assert_called_once_with(self.root, pull_request=True)
        self.assertEqual(
            runner.call_args_list,
            [
                call(REGRESSIONS, cwd=self.root, check=True),
                call(GITLEAKS_REGRESSION, cwd=self.root, check=True),
            ],
        )

    def test_secrets_only_failure_propagates(self) -> None:
        failure = subprocess.CalledProcessError(5, ["gitleaks"])
        with patch("scripts.security.subprocess.run", side_effect=failure) as runner:
            with self.assertRaises(subprocess.CalledProcessError) as caught:
                run_security(self.root, workflows=False, secrets=True)
        self.assertIs(caught.exception, failure)
        runner.assert_called_once()

    def test_secrets_only_cli_selects_secret_scan(self) -> None:
        with patch.object(sys, "argv", ["security.py", "--secrets-only"]):
            with patch("scripts.security.Path.cwd", return_value=self.root):
                with patch("scripts.security.run_security") as run:
                    self.assertEqual(main(), 0)

        run.assert_called_once_with(
            self.root, workflows=False, secrets=True, pull_request=False
        )

    def test_pr_cli_selects_verified_pr_scan(self) -> None:
        with patch.object(
            sys, "argv", ["security.py", "--secrets-only", "--pull-request"]
        ):
            with patch("scripts.security.Path.cwd", return_value=self.root):
                with patch("scripts.security.run_security") as run:
                    self.assertEqual(main(), 0)
        run.assert_called_once_with(
            self.root, workflows=False, secrets=True, pull_request=True
        )

    def test_scanner_regression_failure_propagates(self) -> None:
        failure = subprocess.CalledProcessError(1, REGRESSIONS)
        with patch("scripts.security.subprocess.run", side_effect=[None, failure]):
            with self.assertRaises(subprocess.CalledProcessError):
                run_security(self.root, workflows=False, secrets=True)

    def test_single_purpose_cli_options_are_mutually_exclusive(self) -> None:
        with patch.object(
            sys,
            "argv",
            ["security.py", "--secrets-only", "--workflows-only"],
        ):
            with self.assertRaises(SystemExit) as caught:
                main()
        self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
