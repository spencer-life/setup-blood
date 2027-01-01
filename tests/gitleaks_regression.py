"""Exercise the narrow exception with the real scanner in fresh Git histories."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]
GUIDE = (
    ".agents/skill-catalog/modern-web-guidance/guides/security/"
    "client-side-encryption.md"
)


class GitleaksExceptionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        config = tomllib.loads((SOURCE / "mise.toml").read_text())
        pinned = config["tasks"]["security:secrets"]["tools"]["aqua:gitleaks/gitleaks"]
        version = subprocess.check_output(["gitleaks", "version"], text=True).strip()
        if version != pinned:
            raise RuntimeError("run these regressions through pinned security:secrets")

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.content = (SOURCE / GUIDE).read_bytes()
        self.config = SOURCE / ".gitleaks.toml"

    def commit(self, content: bytes, relative: str = GUIDE) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        shutil.copyfile(self.config, self.root / ".gitleaks.toml")
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Scanner regression",
                "-c",
                "user.email=scanner@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "-c",
                "core.hooksPath=/dev/null",
                "commit",
                "-qm",
                "Fresh squashed upstream fixture",
            ],
            cwd=self.root,
            check=True,
        )

    def scan(self, *, defaults: bool = False, forbidden: str = "") -> list[dict]:
        config = self.root / ".gitleaks.toml"
        if defaults:
            config = self.root / "defaults.toml"
            config.write_text("[extend]\nuseDefault = true\n")
        report = self.root / "findings.json"
        result = subprocess.run(
            [
                "gitleaks",
                "git",
                "--config",
                str(config),
                "--redact",
                "--no-banner",
                "--verbose",
                "--report-format",
                "json",
                "--report-path",
                str(report),
                ".",
            ],
            cwd=self.root,
            text=True,
            capture_output=True,
        )
        # Avoid including scanner output in assertions until redaction is verified.
        if forbidden:
            self.assertFalse(forbidden in result.stdout + result.stderr)
            self.assertFalse(forbidden in report.read_text())
        self.assertIn(result.returncode, (0, 1), result.stderr)
        findings = json.loads(report.read_text())
        self.assertEqual(result.returncode, 1 if findings else 0, result.stderr)
        for finding in findings:
            self.assertEqual(finding["Secret"], "REDACTED")
        return findings

    def assert_algorithm_findings(
        self, findings: list[dict], path: str = GUIDE
    ) -> None:
        self.assertEqual(
            {(f["RuleID"], f["File"], f["StartLine"]) for f in findings},
            {("generic-api-key", path, line) for line in (187, 201)},
        )
        self.assertEqual(len(findings), 2)

    def test_fresh_squashed_upstream_passes_only_with_exact_exception(self) -> None:
        self.commit(self.content)
        self.assert_algorithm_findings(self.scan(defaults=True))
        self.assertEqual(self.scan(), [])

    def test_original_guide_still_scans_in_git_history(self) -> None:
        path = GUIDE.replace("skill-catalog", "skills", 1)
        self.commit(self.content, path)
        self.assert_algorithm_findings(self.scan(defaults=True), path)
        self.assertEqual(self.scan(), [])

    def test_different_key_at_same_path_and_lines_is_still_detected(self) -> None:
        fake = hashlib.sha256(b"synthetic scanner regression fixture").hexdigest()
        lines = self.content.splitlines(keepends=True)
        for number in (187, 201):
            lines[number - 1] = lines[number - 1].replace(
                b"MLKEM768-X25519", fake.encode()
            )
        self.commit(b"".join(lines))
        self.assert_algorithm_findings(self.scan(forbidden=fake))

    def test_same_algorithm_in_another_path_is_still_detected(self) -> None:
        path = "copy/" + GUIDE
        self.commit(self.content, path)
        self.assert_algorithm_findings(self.scan(), path)

    def test_other_default_detector_remains_active_in_the_allowed_file(self) -> None:
        fake = "gh" + "p_" + hashlib.sha256(b"synthetic PAT fixture").hexdigest()[:36]
        lines = self.content.splitlines(keepends=True)
        lines[186] = lines[186].replace(b"MLKEM768-X25519", fake.encode())
        self.commit(b"".join(lines))
        findings = self.scan(forbidden=fake)
        self.assertTrue(
            any(
                f["RuleID"] == "github-pat"
                and f["File"] == GUIDE
                and f["StartLine"] == 187
                for f in findings
            )
        )


if __name__ == "__main__":
    unittest.main()
