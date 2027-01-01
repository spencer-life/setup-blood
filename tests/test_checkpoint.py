"""Use two disposable repositories to recover a checkpoint without the worker."""

from __future__ import annotations

import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.checkpoint import checkpoint, destination, git

REPO = "owner/example"
BRANCH = "fix/early"
REF = f"refs/heads/{BRANCH}"


class CheckpointTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.remote = self.root / "upstream.git"
        self.worker = self.root / "worker"
        git(self.root, "init", "--bare", "-b", "main", str(self.remote))
        git(self.root, "init", "-b", "main", str(self.worker))
        git(self.worker, "config", "user.name", "Test")
        git(self.worker, "config", "user.email", "test@example.com")
        git(self.worker, "remote", "add", "origin", str(self.remote))
        self.base = self.commit("base")
        git(self.worker, "push", "origin", "main")
        git(self.worker, "switch", "-c", BRANCH)
        self.head = self.commit("step one")

    def commit(self, value: str) -> str:
        (self.worker / "source").write_text(value)
        git(self.worker, "add", "source")
        git(self.worker, "commit", "-qm", value)
        return git(self.worker, "rev-parse", "HEAD")

    def readback(self, endpoint: str) -> dict:
        self.assertEqual(endpoint, f"{REPO}/branches/fix%2Fearly")
        sha = git(self.remote, "rev-parse", REF)
        return {"protected": False, "commit": {"sha": sha}}

    def test_resume_and_incremental_ranges(self) -> None:
        (self.worker / "draft").write_text("not staged")
        output = io.StringIO()
        with (
            patch("scripts.checkpoint.destination", return_value=(REPO, "main")),
            patch("scripts.checkpoint.github", self.readback),
            patch("scripts.checkpoint.scan") as scan,
            contextlib.redirect_stdout(output),
        ):
            checkpoint(self.worker)
            scan.assert_called_once_with(self.worker, self.base, self.head)
            checkpoint(self.worker)
            self.assertEqual(scan.call_count, 1)
            second = self.commit("step two")
            checkpoint(self.worker)
            scan.assert_called_with(self.worker, self.head, second)
        self.assertIn("untracked", output.getvalue())
        clone = self.root / "new-worker"
        git(self.root, "clone", "-b", BRANCH, str(self.remote), str(clone))
        self.assertEqual(git(clone, "rev-parse", "HEAD"), second)
        self.assertEqual((clone / "source").read_text(), "step two")
        self.assertFalse((clone / "draft").exists())
        self.assertEqual(git(self.remote, "rev-parse", "main"), self.base)

    def test_reject_other_destinations_and_public_repos(self) -> None:
        meta = self.worker / ".template"
        meta.mkdir()
        (meta / "metadata.json").write_text(
            json.dumps({"project": REPO, "initialized": True})
        )
        url = f"https://github.com/{REPO}.git"
        git(self.worker, "remote", "set-url", "origin", url)
        info = {"visibility": "public", "full_name": REPO, "default_branch": "main"}
        with patch("scripts.checkpoint.github", return_value=info):
            with self.assertRaises(ValueError):
                destination(self.worker)
            info["visibility"] = "private"
            self.assertEqual(destination(self.worker), (REPO, "main"))
            git(self.worker, "remote", "set-url", "--push", "origin", url + "2")
            with self.assertRaises(ValueError):
                destination(self.worker)

    def test_default_branch_and_detached_head(self) -> None:
        with patch("scripts.checkpoint.destination", return_value=(REPO, BRANCH)):
            with self.assertRaises(ValueError):
                checkpoint(self.worker)
        git(self.worker, "switch", "--detach")
        with self.assertRaises(ValueError):
            checkpoint(self.worker)

    def test_scanner_failure_prevents_publication(self) -> None:
        error = subprocess.CalledProcessError(1, ["gitleaks"])
        with (
            patch("scripts.checkpoint.destination", return_value=(REPO, "main")),
            patch("scripts.checkpoint.scan", side_effect=error),
            self.assertRaises(subprocess.CalledProcessError),
        ):
            checkpoint(self.worker)
        self.assertFalse(git(self.remote, "branch", "--list", BRANCH))

    def test_wrong_readback_does_not_claim_success(self) -> None:
        stale = {"commit": {"sha": self.base}}
        with (
            patch("scripts.checkpoint.destination", return_value=(REPO, "main")),
            patch("scripts.checkpoint.github", return_value=stale),
            patch("scripts.checkpoint.scan"),
            self.assertRaisesRegex(ValueError, "readback"),
        ):
            checkpoint(self.worker)

    def test_protected_or_divergent_branch_stops_before_scan(self) -> None:
        git(self.worker, "push", "origin", BRANCH)
        git(self.worker, "switch", "-c", "fix/other", self.base)
        self.commit("other work")
        git(self.worker, "branch", "-M", BRANCH)
        info = {"protected": True, "commit": {"sha": self.head}}
        with (
            patch("scripts.checkpoint.destination", return_value=(REPO, "main")),
            patch("scripts.checkpoint.github", return_value=info),
            patch("scripts.checkpoint.scan") as scan,
        ):
            with self.assertRaises(ValueError):
                checkpoint(self.worker)
            info["protected"] = False
            with self.assertRaises(subprocess.CalledProcessError):
                checkpoint(self.worker)
            scan.assert_not_called()
        self.assertEqual(git(self.remote, "rev-parse", REF), self.head)
