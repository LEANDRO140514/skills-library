"""Offline regression tests. All credentials are generated synthetic strings."""
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "scan_secrets.py"
spec = importlib.util.spec_from_file_location("cyber_neo_secrets", SCRIPT)
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)


class SecretScannerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.patterns = [(n, re.compile(p), s, d) for n, p, s, d in scanner.PATTERNS]

    def tearDown(self):
        self.temp.cleanup()

    def scan(self, content, relative="app.txt"):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return scanner.scan_file(path, self.patterns, str(self.root))

    def test_json_redacts_entire_line_including_adjacent_secret(self):
        first = "AKIA" + "Q" * 16
        second = "private-value-" + "Z" * 20
        result = self.scan(f'key="{first}"; password="{second}"')
        serialized = json.dumps(result)
        self.assertEqual(len(result), 1)
        for value in (first, second):
            self.assertNotIn(value, serialized)
        self.assertIn("REDACTED", result[0]["evidence"])

    def test_comment_or_public_key_cannot_hide_adjacent_private_key(self):
        private = "sk_live_" + "A" * 28
        public = "pk_test_" + "B" * 28
        for comment in ("TODO replace_me", f'public="{public}"'):
            with self.subTest(comment=comment):
                self.assertEqual(len(self.scan(f'key="{private}" # {comment}')), 1)

    def test_test_directory_does_not_lower_credential_severity(self):
        result = self.scan('key="' + "sk_live_" + "A" * 28 + '"', "tests/fixture.txt")
        self.assertEqual(result[0]["severity"], "critical")

    def test_sandbox_private_key_is_detected(self):
        result = self.scan('stripe="' + "sk_test_" + "A" * 28 + '"')
        self.assertEqual(result[0]["severity"], "high")

    def test_known_public_keys_and_exact_placeholders_are_not_secrets(self):
        for value in ("pk_live_" + "A" * 28, "pk_test_" + "A" * 28,
                      "your_api_key", "example_secret_key"):
            with self.subTest(value_type=value.split("_")[0]):
                self.assertEqual(self.scan(f'api_key="{value}"'), [])

    def test_hidden_configuration_is_scanned_but_git_objects_are_not(self):
        self.scan('key="' + "sk_live_" + "A" * 28 + '"', ".github/config.txt")
        self.scan('key="' + "sk_live_" + "B" * 28 + '"', ".git/objects/blob.txt")
        found, _, _ = scanner.scan_directory(self.root)
        keys = [f for f in found if f["type"] == "Stripe Live Secret Key"]
        self.assertEqual(len(keys), 1)
        self.assertIn(".github", keys[0]["file"])

    def test_cli_is_read_only_and_never_emits_secret(self):
        value = "sk_live_" + "A" * 28
        self.scan(f'key="{value}"')
        before = {p.relative_to(self.root): p.read_bytes()
                  for p in self.root.rglob("*") if p.is_file()}
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.root)],
                                capture_output=True, text=True, check=False, shell=False)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(value, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["findings"])
        after = {p.relative_to(self.root): p.read_bytes()
                 for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_external_file_symlink_is_not_read(self):
        with tempfile.TemporaryDirectory() as outside:
            source = Path(outside) / "outside.txt"
            source.write_text('key="' + "sk_live_" + "A" * 28 + '"')
            link = self.root / "linked.txt"
            try:
                link.symlink_to(source)
            except OSError:
                self.skipTest("Host does not permit symlink creation")
            self.assertTrue(scanner.should_skip_file(link))

    def test_staged_only_fails_closed_instead_of_claiming_clean_index(self):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), "--staged-only"],
                                cwd=self.root, capture_output=True, text=True,
                                check=False, shell=False)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "NOT VERIFIED")

    def test_gitignore_link_is_not_opened(self):
        with tempfile.TemporaryDirectory() as outside:
            source = Path(outside) / "rules"
            source.write_text(".env\n")
            try:
                (self.root / ".gitignore").symlink_to(source)
            except OSError:
                self.skipTest("Host does not permit symlink creation")
            result = scanner.check_gitignore(self.root)
            self.assertEqual(result[0]["type"], "Unverified linked configuration")

    def test_read_failure_is_unverified_not_clean(self):
        path = self.root / "unreadable.txt"
        path.write_text("content")
        with patch("builtins.open", side_effect=PermissionError("sensitive exception text")):
            findings = scanner.scan_file(path, self.patterns, str(self.root))
        self.assertEqual(findings[0]["status"], "NOT VERIFIED")
        self.assertNotIn("sensitive exception text", json.dumps(findings))


if __name__ == "__main__":
    unittest.main()
