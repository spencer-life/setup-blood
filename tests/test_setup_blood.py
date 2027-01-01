"""Test the installer contract offline with disposable originals."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import setup_blood as b


class InstallerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        self.stage = self.tmp / "with space"
        self.stage.mkdir()
        (self.stage / "bin").mkdir()
        self.originals = self.tmp / "originals"
        self.originals.mkdir()

    def binary(self, path, body):
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o700)

    def test_bad_archive(self):
        archive = self.tmp / "archives"
        archive.mkdir()
        (archive / "compiler.tar.gz").write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "Checksum"):
            b.download(self.stage, archive)

    def test_unsafe_link(self):
        (self.stage / "fork").symlink_to(self.originals)
        with self.assertRaisesRegex(ValueError, "Escaping"):
            b.inventory(self.stage)

    def test_manifest_drift(self):
        self.stage.chmod(0o700)
        (self.stage / "manifest.json").write_text("{}")
        (self.stage / "extra").touch()
        with self.assertRaisesRegex(ValueError, "drift"):
            b.validate(self.stage)

    def test_missing_original(self):
        b.configure(self.stage, self.stage, "agent", str(self.originals))
        self.assertFalse(list((self.stage / "shims").iterdir()))

    def test_profiles_and_github(self):
        b.configure(self.stage, self.stage, "tools", str(self.originals))
        self.assertFalse(list((self.stage / "shims").iterdir()))
        path = self.tmp / "paths"
        env = self.tmp / "env"
        with patch.dict(os.environ, GITHUB_PATH=str(path), GITHUB_ENV=str(env)):
            b.activate(self.stage, True)
        self.assertEqual(path.read_text().splitlines(), b.dirs(self.stage)[::-1])
        self.assertIn("BGREP_NO_CACHE=1", env.read_text())

    def test_local_shim_and_bypass(self):
        prior = self.tmp / "previous"
        prior.mkdir()
        for tool in b.LOCAL:
            self.binary(self.originals / tool, 'printf "%s\\n" "$@"; /bin/cat')
            self.binary(prior / tool, "# Local Blood compatibility shim. Old\nexit 12")
        self.binary(self.stage / "bin/bwc", "echo blood")
        b.configure(self.stage, self.stage, "agent", str(self.originals))
        shims = self.stage / "shims"
        self.assertEqual(sorted(p.name for p in shims.iterdir()), sorted(b.LOCAL))
        path = os.pathsep.join(
            map(str, [shims, shims, prior, self.originals, "/usr/bin"])
        )

        def run(*args, off=False):
            return subprocess.run(
                args,
                input=b"input",
                capture_output=True,
                env=dict(os.environ, PATH=path, BLOOD_SHIM_OFF=str(int(off))),
                check=True,
                timeout=3,
            ).stdout

        self.assertEqual(run("wc", "-l"), b"blood\n")
        for name in b.LOCAL:
            with self.subTest(name=name):
                self.assertEqual(
                    run(name, "--unsupported", "two words"),
                    b"--unsupported\ntwo words\ninput",
                )
                self.assertEqual(run(name, "-l", off=True), b"-l\ninput")
        self.assertEqual(run("sed", "-i", "s/a/b/", "file"), b"-i\ns/a/b/\nfile\ninput")
        self.assertEqual(run("sd", "a", "b", "file"), b"a\nb\nfile\ninput")
        (self.stage / "bin/bwc").unlink()
        self.assertEqual(run("wc", "-l"), b"-l\ninput")
