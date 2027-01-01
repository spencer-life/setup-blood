"""Verify source retrieval without calling the network or running remote code."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.project_fixture import INITIALIZED, SOURCE

SCRIPT = SOURCE / ".agents/skill-catalog/animation-playground/scripts/source.py"


@unittest.skipIf(INITIALIZED and not SCRIPT.exists(), "Optional skill removed")
class AnimationSourceTests(unittest.TestCase):
    def setUp(self):
        digest = hashlib.sha256("A🚀B".encode()).hexdigest()
        base = {"id": "example", "format": "tsx", "sha256": digest}
        self.first = dict(base, offset=0, nextOffset=3, source="A🚀")
        self.last = dict(base, offset=3, nextOffset=None, source="B")

    def retrieve(self, chunks, *extra):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "example", "tsx", "--chunks", *extra],
            input=json.dumps(chunks).encode(),
            capture_output=True,
        )

    def test_mixed_mcp_results_and_utf16_offsets(self):
        response = self.retrieve(
            [
                {"structuredContent": self.first},
                {"content": [{"type": "text", "text": json.dumps(self.last)}]},
            ]
        )
        self.assertEqual(response.returncode, 0, response.stderr)
        self.assertEqual(response.stdout, "A🚀B".encode())
        self.assertIn(self.first["sha256"].encode(), response.stderr)

    def test_reject_missing_wrong_or_corrupted_chunks_before_output(self):
        for chunks in (
            [self.first],
            [self.last, self.first],
            [self.first, dict(self.last, id="other")],
            [self.first, dict(self.last, format="html")],
            [self.first, dict(self.last, sha256="0" * 64)],
            [self.first, dict(self.last, source="X")],
        ):
            with self.subTest(chunks=chunks):
                response = self.retrieve(chunks)
                self.assertNotEqual(response.returncode, 0)
                self.assertEqual(response.stdout, b"")

    def test_write_new_file_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.tsx"
            chunks = [self.first, self.last]
            refused = self.retrieve(chunks, "--out", path, "--sha256", "0" * 64)
            self.assertNotEqual(refused.returncode, 0)
            self.assertFalse(path.exists())
            self.assertEqual(self.retrieve(chunks, "--out", path).returncode, 0)
            self.assertNotEqual(self.retrieve(chunks, "--out", path).returncode, 0)
            self.assertEqual(path.read_bytes(), "A🚀B".encode())
