from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from etl_spec_kit import __version__
from etl_spec_kit.cli import main
from etl_spec_kit.installer import (MARKER, SKILLS, inspect_skills, install_skills,
                                    skill_destination, skill_names)
from etl_spec_kit.project import create_feature, init_project
from etl_spec_kit.validation import validate_feature


class KitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_project_install_creates_discoverable_skills(self):
        names = init_project(self.root, "codex")
        self.assertEqual(len(names), 8)
        dest = self.root / ".agents/skills"
        self.assertEqual(inspect_skills(dest), [])
        for name in names:
            text = (dest / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(f"name: {name}", text)
            self.assertTrue((dest / name / "references/stage.md").is_file())
            self.assertTrue((dest / name / "agents/openai.yaml").is_file())

    def test_claude_layout(self):
        init_project(self.root, "claude")
        self.assertEqual(inspect_skills(self.root / ".claude/skills"), [])
        self.assertFalse((self.root / ".agents").exists())

    def test_installed_files_keep_normal_permissions_and_no_staging_directory(self):
        install_skills(self.root)
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), skill_names())
        if sys.platform != "win32":
            self.assertTrue((self.root / "etlkit").stat().st_mode & 0o055)
            self.assertTrue((self.root / "etlkit/SKILL.md").stat().st_mode & 0o044)

    def test_codex_home_override_is_only_global(self):
        with patch.dict("os.environ", {"CODEX_HOME": str(self.root / "custom")}):
            self.assertEqual(skill_destination(self.root, "codex", True), self.root / "custom/skills")
            self.assertEqual(skill_destination(self.root, "codex"), self.root / ".agents/skills")

    def test_repeat_init_preserves_project_decisions(self):
        init_project(self.root, "codex")
        constitution = self.root / ".etlkit/constitution.md"
        constitution.write_text("Use UTC and integer cents", encoding="utf-8")
        init_project(self.root, "codex")
        self.assertEqual(constitution.read_text(encoding="utf-8"), "Use UTC and integer cents")

    def test_refuses_unmanaged_skill_before_writing_other_skills(self):
        dest = self.root / "skills"
        conflict = dest / skill_names()[-1]
        conflict.mkdir(parents=True)
        (conflict / "SKILL.md").write_text("My own instructions", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "not managed"):
            install_skills(dest)
        self.assertEqual(list(dest.iterdir()), [conflict])

    def test_refuses_edited_skill_and_leaves_other_skills_unchanged(self):
        install_skills(self.root)
        file = self.root / "etlkit-specify/SKILL.md"
        file.write_text("locally customized", encoding="utf-8")
        before = (self.root / "etlkit-plan" / MARKER).read_bytes()
        with self.assertRaisesRegex(ValueError, "local changes"):
            install_skills(self.root)
        self.assertEqual((self.root / "etlkit-plan" / MARKER).read_bytes(), before)
        self.assertEqual(file.read_text(encoding="utf-8"), "locally customized")
        self.assertIn("changed", " ".join(inspect_skills(self.root)))

    def test_changed_marker_does_not_authorize_another_skill(self):
        install_skills(self.root)
        marker = self.root / "etlkit-specify" / MARKER
        record = json.loads(marker.read_text(encoding="utf-8"))
        record["name"] = "another-skill"
        marker.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "local changes"):
            install_skills(self.root)

    def test_installer_rejects_traversal_and_arbitrary_skill(self):
        with self.assertRaisesRegex(ValueError, "Unknown"):
            install_skills(self.root, ["../escape"])

    def test_installer_rejects_symlink_destination(self):
        actual = self.root / "actual"
        actual.mkdir()
        link = self.root / "link"
        try:
            link.symlink_to(actual, target_is_directory=True)
        except OSError:
            self.skipTest("Creating symlinks requires an OS privilege")
        with self.assertRaisesRegex(ValueError, "symbolic link"):
            install_skills(link)
        self.assertEqual(list(actual.iterdir()), [])

    def test_feature_rejects_traversal(self):
        init_project(self.root, "codex")
        for slug in ("../escape", "a/b", "C:\\bad", "", "spaces here", "x" * 61):
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                create_feature(self.root, slug)

    def test_feature_numbering_and_current_selection(self):
        init_project(self.root, "codex")
        a = create_feature(self.root, "daily-sales", "门店日销售")
        b = create_feature(self.root, "customer-summary")
        self.assertEqual(a.name, "001-daily-sales")
        self.assertEqual(b.name, "002-customer-summary")
        self.assertIn("门店日销售", (a / "spec.md").read_text(encoding="utf-8"))
        record = json.loads((self.root / ".etlkit/project.json").read_text(encoding="utf-8"))
        self.assertEqual(record["active_feature"], b.name)
        errors, warnings = validate_feature(a)
        self.assertEqual(errors, [])
        self.assertTrue(warnings)
        with self.assertRaisesRegex(ValueError, "already exists"):
            create_feature(self.root, "daily-sales")

    def test_ready_rejects_skeleton(self):
        init_project(self.root, "codex")
        feature = create_feature(self.root, "daily-sales")
        errors, warnings = validate_feature(feature, ready=True)
        self.assertTrue(any("Unresolved" in error for error in errors))
        self.assertIn("Missing implementation artifacts", errors)
        self.assertEqual(warnings, [])

    def test_contract_grain_and_duplicate_fields_are_checked(self):
        init_project(self.root, "codex")
        feature = create_feature(self.root, "daily-sales")
        path = feature / "contract.json"
        contract = json.loads(path.read_text(encoding="utf-8"))
        contract["target"]["grain"] = ["undefined_key"]
        contract["target"]["fields"] *= 2
        path.write_text(json.dumps(contract), encoding="utf-8")
        errors, _ = validate_feature(feature)
        self.assertTrue(any("duplicate field" in e for e in errors))
        self.assertTrue(any("undefined fields" in e for e in errors))

    def test_non_object_and_malformed_contracts_fail_cleanly(self):
        init_project(self.root, "codex")
        feature = create_feature(self.root, "daily-sales")
        for value in ("[]", "{bad", '{"sources":[42]}'):
            (feature / "contract.json").write_text(value, encoding="utf-8")
            errors, _ = validate_feature(feature)
            self.assertTrue(errors)

    def test_empty_and_missing_artifacts_fail(self):
        errors, _ = validate_feature(self.root)
        self.assertTrue(any("Missing artifact" in e for e in errors))
        init_project(self.root, "codex")
        feature = create_feature(self.root, "daily-sales")
        (feature / "quality.md").write_text("", encoding="utf-8")
        errors, _ = validate_feature(feature)
        self.assertIn("Empty artifact: quality.md", errors)

    def test_agent_mismatch_preserves_existing_project(self):
        init_project(self.root, "codex")
        with self.assertRaisesRegex(ValueError, "another configuration"):
            init_project(self.root, "claude")
        self.assertFalse((self.root / ".claude").exists())

    def test_unicode_and_space_project_paths(self):
        project = self.root / "中文 项目"
        init_project(project, "generic")
        feature = create_feature(project, "daily-sales")
        self.assertEqual(validate_feature(feature)[0], [])

    def test_cli_from_outside_checkout(self):
        result = subprocess.run([sys.executable, "-m", "etl_spec_kit", "init",
            str(self.root / "outside"), "--agent", "codex"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "outside/.agents/skills/etlkit/SKILL.md").is_file())

    def test_cli_doctor_catches_changed_skill(self):
        dest = self.root / "skills"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["skills", "install", "--dest", str(dest)]), 0)
            self.assertEqual(main(["doctor", "--dest", str(dest)]), 0)
            (dest / "etlkit-plan/SKILL.md").write_text("edited", encoding="utf-8")
            self.assertEqual(main(["doctor", "--dest", str(dest)]), 1)

    def test_cli_version(self):
        result = subprocess.run([sys.executable, "-m", "etl_spec_kit", "--version"], capture_output=True, text=True)
        self.assertEqual(result.stdout.strip(), f"etl-spec-kit {__version__}")


if __name__ == "__main__":
    unittest.main()
