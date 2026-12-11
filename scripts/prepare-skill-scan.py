#!/usr/bin/env python3
"""Prepare the exact, hash-bound Cyber Neo scan exceptions approved by the user.

No scanner thresholds, rule definitions or source files are changed. The helper
fails closed on any scope/hash mismatch and writes a new temporary scan copy.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
import tempfile

SKILL = "seguridad/mias/cyber-neo"
APPROVED_PATHS = frozenset({
    "references/cicd-security.md", "references/controls-27.md",
    "references/cwe-top-25.md", "references/iac-docker.md",
    "references/lang-javascript.md", "references/lang-python.md",
    "references/owasp-top-10.md", "references/secrets-patterns.md",
    "references/supply-chain.md", "references/web-security-patterns.md",
    "scripts/scan_secrets.py",
})


def digest(content):
    # Approval hashes refer to Git text blobs (LF), including on CRLF checkouts.
    return hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest().upper()


def prepare_scan(repo_root, skill, output_root, manifest, receipt=None):
    repo_root = Path(repo_root).resolve()
    if skill != SKILL or manifest.get("skill") != SKILL:
        raise ValueError("Exception manifest applies only to " + SKILL)
    if manifest.get("schema_version") != 1 or manifest.get("approval", {}).get("status") != "approved":
        raise ValueError("Missing explicit approved exception record")
    entries = manifest.get("files", [])
    if not isinstance(entries, list) or len(entries) != len(APPROVED_PATHS):
        raise ValueError("Approved exception list must contain exactly 11 files")
    names = [entry.get("path") for entry in entries if isinstance(entry, dict)]
    if len(set(names)) != 11 or set(names) != APPROVED_PATHS:
        raise ValueError("Exception list differs from the approved exact-file scope")
    source = repo_root / SKILL
    if not (source / "SKILL.md").is_file():
        raise ValueError("Skill source is missing")
    if source.resolve() != source or not source.resolve().is_relative_to(repo_root):
        raise ValueError("Linked or external skill roots are not supported")
    # Reject links throughout the source, not only the excluded files. The copy
    # must not follow an external file/directory disguised as skill content.
    for path in source.rglob("*"):
        if path.is_symlink() or not path.resolve().is_relative_to(source):
            raise ValueError("Linked or external source entry: " + path.relative_to(source).as_posix())
    verified = []
    for entry in entries:
        name = entry["path"]
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts or any(c in name for c in "*?[]\\"):
            raise ValueError("Exception paths must be exact relative filenames")
        path = source / name
        if not path.is_file():
            raise ValueError("Approved file is missing: " + name)
        actual = digest(path.read_bytes())
        if actual != entry.get("sha256_git_blob"):
            raise ValueError("Approved hash mismatch; renewed review required: " + name)
        verified.append({"path": name, "sha256_git_blob": actual, "rules": entry["rules"]})
    output_root = Path(output_root).resolve()
    if output_root == source or output_root.is_relative_to(source):
        raise ValueError("Scan output must be outside the skill source")
    if receipt and (Path(receipt).resolve() == source or Path(receipt).resolve().is_relative_to(source)):
        raise ValueError("Receipt must be outside the skill source")
    output_root.mkdir(parents=True, exist_ok=True)
    parent = Path(tempfile.mkdtemp(prefix="cyber-neo-approved-", dir=output_root))
    destination = parent / "cyber-neo"
    # Copy only after every approval/hash check succeeds. Check the copied bytes
    # again before exclusion so a source change during copying fails closed.
    shutil.copytree(source, destination, symlinks=True)
    for path in destination.rglob("*"):
        if path.is_symlink() or not path.resolve().is_relative_to(destination):
            raise ValueError("Linked entry appeared while copying")
    for entry in verified:
        path = destination / entry["path"]
        if not path.is_file() or digest(path.read_bytes()) != entry["sha256_git_blob"]:
            raise ValueError("Approved file changed during copying: " + entry["path"])
    for entry in verified:
        (destination / entry["path"]).unlink()
    if receipt:
        receipt_path = Path(receipt)
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        receipt_path.write_text(json.dumps({
            "skill": SKILL, "source": str(source), "scan_target": str(destination),
            "approval": manifest["approval"], "excluded_files": verified,
            "excluded_count": len(verified), "thresholds_changed": False,
            "scanner_pin": "2.9.6", "promotion": "not performed", "deployment": "not performed",
        }, indent=2) + "\n", encoding="utf-8")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", choices=[SKILL])
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    manifest_path = root / "docs/scan-exceptions/cyber-neo.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        result = prepare_scan(root, args.skill, args.output_root, manifest, args.receipt)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("Approved scan preparation failed: " + str(exc), file=sys.stderr)
        return 1
    print(result.as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
