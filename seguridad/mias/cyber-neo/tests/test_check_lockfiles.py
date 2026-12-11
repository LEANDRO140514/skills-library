"""Ensure lifecycle-hook evidence cannot disclose embedded credentials."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_lockfiles.py"
spec = importlib.util.spec_from_file_location("cyber_neo_locks", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class LockEvidenceTests(unittest.TestCase):
    def test_invalid_manifest_is_unverified_not_clean(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "package.json").write_text("{invalid-json")
            findings = checker.check_npm_package_json(root)
            self.assertEqual(findings[0]["status"], "NOT VERIFIED")
            self.assertNotIn("invalid-json", json.dumps(findings))

    def test_ignore_comments_and_version_values_are_not_echoed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            synthetic = "private-fixture-" + "R" * 30
            (root / ".gitignore").write_text("package-lock.json # " + synthetic)
            (root / "package.json").write_text(json.dumps({
                "dependencies": {"package-a": ">=1.0.0 " + synthetic}}))
            (root / "requirements.txt").write_text(synthetic + ">=1.0")
            findings = checker.check_gitignore_for_lockfiles(root, ["package-lock.json"])
            findings += checker.check_npm_package_json(root)
            findings += checker.check_pip_requirements(root)
            self.assertEqual(len(findings), 3)
            self.assertNotIn(synthetic, json.dumps(findings))

    def test_configuration_link_outside_target_is_reported_not_read(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            source = Path(outside) / "manifest.json"
            source.write_text('{"scripts":{"postinstall":"private-value"}}')
            try:
                (root / "package.json").symlink_to(source)
            except OSError:
                self.skipTest("Host does not permit symlink creation")
            findings = checker.check_npm_package_json(root)
            self.assertEqual(findings[0]["type"], "Unverified linked configuration")
            self.assertNotIn("private-value", json.dumps(findings))

    def test_lifecycle_body_is_redacted_without_running_it(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            synthetic = "private-fixture-" + "Q" * 30
            manifest = {"scripts": {"postinstall": "echo " + synthetic}}
            path = root / "package.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            before = path.read_bytes()
            findings = checker.check_npm_package_json(root)
            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0]["type"], "Lifecycle script detected")
            self.assertNotIn(synthetic, json.dumps(findings))
            self.assertIn("postinstall", findings[0]["evidence"])
            self.assertIn("REDACTED", findings[0]["evidence"])
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(root.iterdir()), [path])


if __name__ == "__main__":
    unittest.main()
