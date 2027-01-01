from __future__ import annotations

import tempfile
import tomllib
import unittest
from pathlib import Path

from scripts.mise_project import environment


class MiseProjectTests(unittest.TestCase):
    def test_isolates_tools_and_tasks_without_mutating_inherited_config(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / "global"
            original.mkdir()
            file = original / "config.toml"
            file.write_text('[tools]\nnode = "latest"\n')
            inherited = {
                "MISE_CONFIG_DIR": str(original),
                "HTTPS_PROXY": "proxy",
                "MISE_GITHUB_TOKEN": "test-placeholder",
                "PATH": "/bin",
                "MISE_CONFIG_FILE": str(file),
                "MISE_ENV": "unrelated",
                "MISE_OVERRIDE_CONFIG_FILENAMES": "other.toml",
            }
            env = environment(root, inherited)
            self.assertEqual(file.read_text(), '[tools]\nnode = "latest"\n')
            self.assertNotEqual(env["MISE_CONFIG_DIR"], str(original))
            self.assertTrue(Path(env["UV_CACHE_DIR"]).is_relative_to(root))
            config = tomllib.loads(Path(env["MISE_GLOBAL_CONFIG_FILE"]).read_text())
            self.assertNotIn("tools", config)
            for key in (
                "MISE_CONFIG_FILE",
                "MISE_ENV",
                "MISE_OVERRIDE_CONFIG_FILENAMES",
            ):
                self.assertNotIn(key, env)
            self.assertEqual(
                env["MISE_SYSTEM_CONFIG_FILE"], env["MISE_GLOBAL_CONFIG_FILE"]
            )
            self.assertEqual(config["task_config"]["includes"], [])
            self.assertEqual(
                config["settings"]["task"]["disable_paths"], [str(original / "tasks")]
            )
            self.assertEqual(env["HTTPS_PROXY"], inherited["HTTPS_PROXY"])
            self.assertEqual(env["MISE_GITHUB_TOKEN"], inherited["MISE_GITHUB_TOKEN"])

    def test_base_setup_supplies_uv_before_locked_pyflakes_tasks(self):
        root = Path(__file__).resolve().parents[1]
        config = tomllib.loads((root / "mise.toml").read_text())
        lock = tomllib.loads((root / "mise.lock").read_text())
        self.assertIn("uv", config["tools"])
        self.assertIn("pipx:pyflakes", config["tools"])
        self.assertEqual(config["tools"]["uv"], lock["tools"]["uv"][0]["version"])
        self.assertIn("uv", lock["tools"]["pipx:pyflakes"][0])
        self.assertTrue(config["tool_config"]["locked"])
        self.assertIn("mise install --locked", config["tasks"]["setup"]["run"])

    def test_loaded_graph_ignores_inherited_file_and_environment_selection(self):
        import os
        import shutil
        import subprocess

        binary = shutil.which("mise")
        if binary is None:
            self.skipTest("mise binary unavailable for read-only config discovery")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project"
            root.mkdir()
            (root / "mise.toml").write_text('[tools]\npython = "3.12.15"\n')
            selected = root / "mise.unrelated.toml"
            selected.write_text('[tools]\nnode = "latest"\n')
            outside = Path(directory) / "outside.toml"
            outside.write_text('[tools]\njava = "latest"\n')
            inherited = dict(
                os.environ, MISE_CONFIG_FILE=str(outside), MISE_ENV="unrelated"
            )
            result = subprocess.run(
                [binary, "config", "ls"],
                cwd=root,
                env=environment(root, inherited),
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("mise.toml", result.stdout)
            self.assertNotIn("outside.toml", result.stdout)
            self.assertNotIn("mise.unrelated.toml", result.stdout)
