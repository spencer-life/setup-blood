from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import project_adapt
from scripts.agent_map import validate as validate_map
from scripts.skill_packages import (
    MANIFEST,
    directory_id,
    object_id,
    package_path,
    validate,
)
from tests.project_fixture import (
    INITIALIZED,
    SOURCE,
    initialize_fixture,
    navigation_fixture,
)


class SkillPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.package = self.root / ".agents/skills/demo"
        self.package.mkdir(parents=True)
        (self.package / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Read-only demonstration.\n---\n\n"
            "# Demo\n\nRead references/detail.md.\n"
        )
        (self.package / "references").mkdir()
        (self.package / "references/detail.md").write_bytes(b"Exact source.\r\n")
        notice = self.root / ".agents/skill-notices/example--skills/LICENSE"
        notice.parent.mkdir(parents=True)
        notice.write_bytes(b"Upstream license notice\n")
        digest, count = directory_id(self.package)
        self.data = {
            "version": 1,
            "reviewed_on": "2026-10-20",
            "project_owned": [],
            "sources": {
                "example--skills": {
                    "repository": "example/skills",
                    "revision": "1" * 40,
                    "notices": {
                        "LICENSE": {
                            "upstream_path": "LICENSE",
                            "blob": object_id("blob", notice.read_bytes()),
                        }
                    },
                }
            },
            "packages": {
                "demo": {
                    "source": "example--skills",
                    "path": "skills/demo",
                    "tree": digest,
                    "files": count,
                }
            },
        }
        self.write()

    def tearDown(self):
        self.temp.cleanup()

    def write(self):
        (self.root / MANIFEST).write_text(json.dumps(self.data))

    def test_complete_upstream_without_optional_metadata_is_valid(self):
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(validate(self.root), [])
        self.assertFalse((self.package / "agents/openai.yaml").exists())
        self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_tree_identity_matches_git_for_nested_bytes_and_modes(self):
        for name in ("ref", "ref.c", "ref0"):
            (self.package / name).write_bytes(b"No newline")
        script = self.package / "script"
        script.write_bytes(b"#!/bin/sh\nexit 0\n")
        script.chmod(0o755)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(
            ["git", "-c", "core.autocrlf=false", "add", "--", ".agents"],
            cwd=self.root,
            check=True,
        )
        tree = subprocess.check_output(
            ["git", "write-tree"], cwd=self.root, text=True
        ).strip()
        expected = subprocess.check_output(
            ["git", "rev-parse", f"{tree}:.agents/skills/demo"],
            cwd=self.root,
            text=True,
        ).strip()
        self.assertEqual(directory_id(self.package)[0], expected)
        self.assertEqual(
            validate(self.root), ["skill packages: upstream tree differs for demo"]
        )

    def test_missing_changed_or_extra_resource_is_rejected(self):
        path = self.package / "references/detail.md"
        original = path.read_bytes()
        for change in ("changed", "missing", "extra"):
            with self.subTest(change=change):
                if change == "changed":
                    path.write_bytes(b"Locally summarized source\n")
                elif change == "missing":
                    path.unlink()
                else:
                    (self.package / "LOCAL.md").write_text("Added policy")
                self.assertTrue(any("tree differs" in e for e in validate(self.root)))
                path.write_bytes(original)
                (self.package / "LOCAL.md").unlink(missing_ok=True)
        self.assertEqual(validate(self.root), [])

    def test_executable_mode_drift_is_rejected(self):
        path = self.package / "SKILL.md"
        path.chmod(0o755)
        if os.name == "nt" and not path.stat().st_mode & 0o111:
            self.skipTest("Windows chmod cannot set POSIX executable bits")
        self.assertTrue(any("tree differs" in e for e in validate(self.root)))

    def test_notice_drift_is_rejected(self):
        notice = self.root / ".agents/skill-notices/example--skills/LICENSE"
        notice.write_text("Missing attribution")
        self.assertTrue(any("changed notice" in e for e in validate(self.root)))

    def test_symlinks_are_rejected_even_when_they_point_inside(self):
        resource = self.package / "references/detail.md"
        original = resource.read_bytes()
        target = self.root / "inside.md"
        target.write_bytes(original)
        resource.unlink()
        resource.symlink_to(target)
        self.assertTrue(any("symlink" in e for e in validate(self.root)))
        resource.unlink()
        resource.write_bytes(original)
        directory = self.root / ".agents/skills"
        moved = self.root / "moved-skills"
        directory.rename(moved)
        directory.symlink_to(moved, target_is_directory=True)
        self.assertTrue(any("symlink" in e for e in validate(self.root)))

    def test_symlinked_manifest_is_rejected(self):
        manifest = self.root / MANIFEST
        moved = self.root / "source-manifest.json"
        manifest.rename(moved)
        manifest.symlink_to(moved)
        self.assertTrue(any("symlink" in e for e in validate(self.root)))

    def test_unsafe_source_or_notice_paths_are_rejected(self):
        original = copy.deepcopy(self.data)
        for field in ("package", "notice"):
            for value in ("../escape", "/absolute", "a//b", "a\\b", "https://host"):
                with self.subTest(field=field, value=value):
                    self.data = copy.deepcopy(original)
                    if field == "package":
                        self.data["packages"]["demo"]["path"] = value
                    else:
                        self.data["sources"]["example--skills"]["notices"]["LICENSE"][
                            "upstream_path"
                        ] = value
                    self.write()
                    self.assertTrue(validate(self.root))

    def test_invalid_manifest_fails_without_a_traceback(self):
        original = copy.deepcopy(self.data)
        cases = [
            lambda d: d.update(version=True),
            lambda d: d.update(reviewed_on="2026-99-99"),
            lambda d: d.update(packages=[]),
            lambda d: d.pop("project_owned"),
            lambda d: d.update(project_owned={}),
            lambda d: d.update(project_owned=[[]]),
            lambda d: d.update(project_owned=["../escape"]),
            lambda d: d.update(project_owned=["local", "local"]),
            lambda d: d.update(project_owned=["demo"]),
            lambda d: d["packages"]["demo"].update(files=True),
            lambda d: d["packages"]["demo"].update(tree="not-a-hash"),
            lambda d: d["packages"]["demo"].update(source="missing"),
            lambda d: d["sources"]["example--skills"].update(revision="main"),
            lambda d: d["sources"]["example--skills"].update(notices={}),
            lambda d: d["sources"]["example--skills"].update(license_declaration=[]),
        ]
        for index, mutate in enumerate(cases):
            with self.subTest(index=index):
                self.data = copy.deepcopy(original)
                mutate(self.data)
                self.write()
                self.assertTrue(validate(self.root))
        (self.root / MANIFEST).write_text("{invalid json")
        self.assertTrue(validate(self.root))

    def test_removing_manifest_does_not_silently_skip_bundled_skills(self):
        (self.root / MANIFEST).unlink()
        self.assertTrue(
            any("missing source manifest" in e for e in validate(self.root))
        )

    def test_project_owned_skills_can_coexist(self):
        local = self.root / ".agents/skills/my-project"
        local.mkdir()
        (local / "SKILL.md").write_text(
            "---\nname: my-project\ndescription: Project-owned workflow.\n---\n\n"
            "# Project workflow\n\nRun the project's checks.\n"
        )
        self.assertEqual(
            validate(self.root),
            ["skill packages: unclassified skill directory: my-project"],
        )
        self.data["project_owned"].append("my-project")
        self.write()
        self.assertEqual(validate(self.root), [])

    def test_project_owned_list_rejects_missing_or_symlinked_directories(self):
        self.data["project_owned"].append("my-project")
        self.write()
        self.assertEqual(
            validate(self.root),
            ["skill packages: missing project-owned skill directory: my-project"],
        )
        local = self.root / ".agents/skills/my-project"
        local.symlink_to(self.package, target_is_directory=True)
        self.assertTrue(any("symlink" in e for e in validate(self.root)))

    def test_unclassified_empty_directory_is_rejected(self):
        (self.root / ".agents/skills/orphan").mkdir()
        self.assertEqual(
            validate(self.root),
            ["skill packages: unclassified skill directory: orphan"],
        )

    def test_minimal_project_without_bundled_skills_is_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(validate(Path(directory)), [])

    def test_freshness_cannot_hide_modified_or_unlisted_nested_manifests(self):
        from scripts import freshness

        (self.root / "mise.toml").write_text("[tools]\n")
        nested = self.package / "package.json"
        nested.write_text("{}")
        with patch.object(freshness, "tool_inventory", return_value=[]):
            report = freshness.inventory(self.root)
        self.assertEqual(report["exit_code"], 2)
        self.assertTrue(any("skill integrity" in e for e in report["errors"]))
        nested.unlink()
        local = self.root / ".agents/skills/local-only"
        local.mkdir()
        (local / "package.json").write_text("{}")
        self.data["project_owned"].append("local-only")
        self.write()
        with patch.object(freshness, "tool_inventory", return_value=[]):
            report = freshness.inventory(self.root)
        self.assertEqual(report["exit_code"], 2)
        self.assertTrue(any("nested/alternate" in e for e in report["errors"]))

    def test_validator_never_executes_a_bundled_program(self):
        with patch("subprocess.run", side_effect=AssertionError("must not execute")):
            self.assertEqual(validate(self.root), [])


class RepositorySkillIntegrationTests(unittest.TestCase):
    def copy_skills(self, root):
        """Leave local agent state and unrelated application files behind."""
        for folder in ("skills", "skill-catalog", "skill-notices"):
            source = SOURCE / ".agents" / folder
            if source.exists():
                shutil.copytree(source, root / ".agents" / folder, symlinks=True)
        (root / ".agents").mkdir(exist_ok=True)
        shutil.copy2(SOURCE / MANIFEST, root / MANIFEST)

    def test_removing_agent_browser_entry_leaves_rejected_orphan(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_skills(root)
            manifest = root / MANIFEST
            data = json.loads(manifest.read_text())
            browser = package_path(root, "agent-browser")
            if INITIALIZED and "agent-browser" not in data["packages"]:
                self.assertFalse(browser.exists())
                browser.mkdir(parents=True)
                (browser / "SKILL.md").write_text("Unclassified package")
            else:
                del data["packages"]["agent-browser"]
            manifest.write_text(json.dumps(data))
            self.assertTrue((browser / "SKILL.md").is_file())
            self.assertEqual(
                validate(root),
                ["skill packages: unclassified skill directory: agent-browser"],
            )

    def test_repository_packages_and_index_match(self):
        self.assertEqual(validate(SOURCE), [])
        data = json.loads((SOURCE / MANIFEST).read_text())
        index = (SOURCE / "docs/skills.md").read_text()
        attrs = (SOURCE / ".gitattributes").read_text().splitlines()
        config = tomllib.loads((SOURCE / ".rumdl.toml").read_text())
        for name in data["packages"]:
            with self.subTest(skill=name):
                self.assertIn(f"`{name}`", index)
                self.assertTrue((package_path(SOURCE, name) / "SKILL.md").is_file())
                for root in (".agents/skills", ".agents/skill-catalog"):
                    self.assertIn(f"/{root}/{name}/** -text", attrs)
                    self.assertIn(f"{root}/{name}/**", config["global"]["exclude"])
        self.assertFalse((SOURCE / ".agents/skills/manifest.json").exists())
        self.assertFalse(
            (
                SOURCE / ".template/skills/fluid-functionalism/agents/openai.yaml"
            ).exists()
        )

    def test_explicit_only_source_flags_are_preserved(self):
        packages = json.loads((SOURCE / MANIFEST).read_text())["packages"]
        for name in ("ask-emil", "learn-taste", "pick-ui-library", "prototype"):
            with self.subTest(skill=name):
                path = package_path(SOURCE, name)
                if INITIALIZED and name not in packages:
                    self.assertFalse(path.exists())
                    continue
                self.assertIn(
                    "disable-model-invocation: true", (path / "SKILL.md").read_text()
                )
                self.assertFalse((path / "agents/openai.yaml").exists())

    def test_generated_adaptation_preserves_packages_and_routes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project"
            navigation_fixture(root)
            self.copy_skills(root)
            initialize_fixture(root)
            original_agents = (root / "AGENTS.md").read_text()
            original_map = (root / "docs/agent-map.json").read_text()
            for scope in ("undecided", "ui", "established-non-ui"):
                with self.subTest(scope=scope):
                    (root / "AGENTS.md").write_text(original_agents)
                    (root / "docs/agent-map.json").write_text(original_map)
                    project_adapt.apply_changes(root, project_adapt.plan(root, scope))
                    self.assertEqual(validate(root), [])
                    self.assertEqual(validate_map(root), [])

    def test_freshness_identifies_pristine_tool_manifest_without_app_install(self):
        from scripts import freshness

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_skills(root)
            (root / "mise.toml").write_text("[tools]\n")
            with (
                patch.object(freshness, "tool_inventory", return_value=[]),
                patch.object(freshness, "query", side_effect=AssertionError("offline")),
            ):
                report = freshness.inventory(root)
        self.assertEqual(report["errors"], [])
        inputs = report["bundled_skill_runtime_inputs"]
        packages = json.loads((SOURCE / MANIFEST).read_text())["packages"]
        if not INITIALIZED or "fluid-functionalism" in packages:
            self.assertEqual(len(inputs), 1)
            self.assertEqual(inputs[0]["skill"], "fluid-functionalism")
            self.assertEqual(inputs[0]["status"], "runtime-not-audited")
        else:
            self.assertEqual(inputs, [])
        self.assertNotIn("application_adapter", report)

    def test_no_task_import_or_probe_infrastructure_remains(self):
        for name in ("import", "probe"):
            self.assertFalse((SOURCE / f".template/skill-{name}-83.py").exists())
            self.assertFalse(
                (SOURCE / f".github/workflows/skill-{name}-83.yml").exists()
            )
