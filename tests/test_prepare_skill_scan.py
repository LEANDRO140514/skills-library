"""Regression coverage for the exact-file, approved-hash scan scope."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/prepare-skill-scan.py"
spec = importlib.util.spec_from_file_location("approved_scan", SCRIPT)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


class ApprovedScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.source = self.root / helper.SKILL
        self.source.mkdir(parents=True)
        self.keep = ["SKILL.md", "scripts/check_lockfiles.py", "tests/test_example.py",
                     "evals/evals.json", "references/future-reference.md"]
        for name in self.keep + list(helper.APPROVED_PATHS):
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(("fixture " + name + "\n").encode())
        self.manifest = {"schema_version": 1, "skill": helper.SKILL,
                         "approval": {"status": "approved"}, "files": [
                             {"path": name, "sha256_git_blob": helper.digest((self.source/name).read_bytes()),
                              "rules": ["fixture-rule"]} for name in sorted(helper.APPROVED_PATHS)]}
        self.out = self.root / "scan-copies"

    def tearDown(self):
        self.temp.cleanup()

    def prepare(self, manifest=None, output=None, receipt=None):
        return helper.prepare_scan(self.root, helper.SKILL, output or self.out,
                                   manifest or self.manifest, receipt)

    def test_only_11_approved_files_excluded_and_source_unchanged(self):
        before = {p.relative_to(self.source): p.read_bytes() for p in self.source.rglob("*") if p.is_file()}
        target = self.prepare(receipt=self.root/"receipt.json")
        self.assertTrue(all((target/name).is_file() for name in self.keep))
        self.assertTrue(all(not (target/name).exists() for name in helper.APPROVED_PATHS))
        self.assertEqual(before, {p.relative_to(self.source): p.read_bytes()
                                 for p in self.source.rglob("*") if p.is_file()})
        self.assertEqual(json.loads((self.root/"receipt.json").read_text())["excluded_count"], 11)

    def test_hash_drift_fails_before_creating_copy(self):
        (self.source/next(iter(helper.APPROVED_PATHS))).write_text("changed")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            self.prepare()
        self.assertFalse(self.out.exists())

    def test_missing_approved_file_fails_closed(self):
        (self.source/next(iter(helper.APPROVED_PATHS))).unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            self.prepare()

    def test_crlf_matches_approved_lf_git_blob(self):
        for name in helper.APPROVED_PATHS:
            path = self.source/name
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.assertTrue(self.prepare().is_dir())

    def test_approval_required(self):
        self.manifest["approval"]["status"] = "proposed"
        with self.assertRaisesRegex(ValueError, "approval|approved"):
            self.prepare()

    def test_extra_or_duplicate_path_not_approved(self):
        for extra in (self.manifest["files"][0], {"path": "SKILL.md"}):
            with self.subTest(extra=extra):
                manifest = copy.deepcopy(self.manifest)
                manifest["files"].append(extra)
                with self.assertRaises(ValueError):
                    self.prepare(manifest)

    def test_replacing_path_with_wildcard_or_traversal_is_rejected(self):
        for name in ("references/**", "../outside", "SKILL.md"):
            with self.subTest(name=name):
                manifest = copy.deepcopy(self.manifest)
                manifest["files"][0]["path"] = name
                with self.assertRaises(ValueError):
                    self.prepare(manifest)

    def test_output_and_receipt_cannot_mutate_skill(self):
        with self.assertRaises(ValueError):
            self.prepare(output=self.source/"output")
        with self.assertRaises(ValueError):
            self.prepare(receipt=self.source/"receipt.json")

    def test_manifest_cannot_apply_to_another_skill(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["skill"] = "other/skill"
        with self.assertRaises(ValueError):
            self.prepare(manifest)


if __name__ == "__main__":
    unittest.main()
