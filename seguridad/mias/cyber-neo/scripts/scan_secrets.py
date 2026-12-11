#!/usr/bin/env python3
"""
Cyber Neo — Secret Scanner
Batch regex-based secret detection across project files.
Outputs JSON array of findings for integration with the main agent.

Usage:
    python3 scan_secrets.py <target_dir>
    --staged-only is disabled: current-tree evidence cannot attest index contents.
    python3 scan_secrets.py <target_dir> --json     # JSON output (default)
    python3 scan_secrets.py <target_dir> --summary  # Summary output
"""

import json
import os
import re
import sys
from pathlib import Path

# ─── Configuration ───────────────────────────────────────────────────────────

MAX_FILE_SIZE_KB = 500
MAX_LINE_LENGTH = 2000

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "env",
    ".tox", ".mypy_cache", ".pytest_cache", "dist", "build",
    ".next", ".nuxt", "vendor", "target", "Pods", ".gradle",
    "coverage", ".nyc_output", ".cache", "bower_components",
}

SKIP_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".webp",
    ".woff", ".woff2", ".ttf", ".eot", ".otf",
    ".mp3", ".mp4", ".avi", ".mov", ".webm",
    ".zip", ".tar", ".gz", ".bz2", ".7z", ".rar",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx",
    ".pyc", ".pyo", ".class", ".o", ".so", ".dylib", ".dll",
    ".exe", ".bin", ".dat", ".db", ".sqlite", ".sqlite3",
    ".lock",  # Lock files have long hashes that trigger false positives
    ".map",
}

SKIP_FILES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "Pipfile.lock", "poetry.lock", "Cargo.lock", "Gemfile.lock",
    "go.sum", "composer.lock",
}

# ─── Secret Patterns ────────────────────────────────────────────────────────
# Each pattern: (name, regex, severity, description)

PATTERNS = [
    # AWS
    ("AWS Access Key ID", r"AKIA[0-9A-Z]{16}", "critical",
     "AWS access key ID — provides direct access to AWS services"),
    ("AWS Secret Access Key", r"(?i)aws_secret_access_key\s*[=:]\s*['\"]?[A-Za-z0-9/+=]{40}['\"]?", "critical",
     "AWS secret access key"),
    ("AWS MWS Key", r"amzn\.mws\.[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "critical",
     "Amazon MWS auth token"),

    # GCP
    ("GCP API Key", r"AIza[0-9A-Za-z_-]{35}", "high",
     "Google Cloud API key"),
    ("GCP Service Account", r'"type"\s*:\s*"service_account"', "critical",
     "GCP service account JSON key file"),

    # Azure
    ("Azure Connection String", r"(?i)DefaultEndpointsProtocol=https;AccountName=[^;]+;AccountKey=[A-Za-z0-9+/=]{88}", "critical",
     "Azure Storage connection string"),

    # GitHub
    ("GitHub PAT (classic)", r"ghp_[A-Za-z0-9_]{36}", "critical",
     "GitHub personal access token"),
    ("GitHub OAuth", r"gho_[A-Za-z0-9_]{36}", "critical",
     "GitHub OAuth access token"),
    ("GitHub App Token", r"ghu_[A-Za-z0-9_]{36}", "high",
     "GitHub user-to-server token"),
    ("GitHub App Install Token", r"ghs_[A-Za-z0-9_]{36}", "high",
     "GitHub server-to-server token"),
    ("GitHub Refresh Token", r"ghr_[A-Za-z0-9_]{36}", "critical",
     "GitHub refresh token"),
    ("GitHub Fine-Grained PAT", r"github_pat_[A-Za-z0-9_]{22,255}", "critical",
     "GitHub fine-grained personal access token"),

    # GitLab
    ("GitLab PAT", r"glpat-[A-Za-z0-9_-]{20}", "critical",
     "GitLab personal access token"),

    # Slack
    ("Slack Bot Token", r"xoxb-[0-9]{10,13}-[0-9]{10,13}-[A-Za-z0-9]{24}", "critical",
     "Slack bot token"),
    ("Slack User Token", r"xoxp-[0-9]{10,13}-[0-9]{10,13}-[0-9]{10,13}-[a-f0-9]{32}", "critical",
     "Slack user token"),
    ("Slack Webhook", r"https://hooks\.slack\.com/services/T[A-Z0-9]{8,}/B[A-Z0-9]{8,}/[A-Za-z0-9]{24}", "high",
     "Slack incoming webhook URL"),

    # Stripe
    ("Stripe Live Secret Key", r"sk_live_[0-9a-zA-Z]{24,}", "critical",
     "Stripe live secret key — can charge real money"),
    ("Stripe Test Secret Key", r"sk_test_[0-9a-zA-Z]{24,}", "high",
     "Stripe test secret key — private even in sandbox"),
    ("Stripe Restricted Key", r"rk_live_[0-9a-zA-Z]{24,}", "critical",
     "Stripe restricted API key"),

    # Twilio
    ("Twilio API Key", r"SK[0-9a-fA-F]{32}", "high",
     "Twilio API key"),

    # SendGrid
    ("SendGrid API Key", r"SG\.[A-Za-z0-9_-]{22}\.[A-Za-z0-9_-]{43}", "critical",
     "SendGrid API key"),

    # Mailgun
    ("Mailgun API Key", r"key-[0-9a-zA-Z]{32}", "high",
     "Mailgun API key"),

    # Firebase
    ("Firebase Config", r"(?i)firebase[A-Za-z]*\s*[=:]\s*['\"][A-Za-z0-9_-]+['\"]", "medium",
     "Firebase configuration value"),

    # Database Connection Strings
    ("PostgreSQL Connection", r"postgres(?:ql)?://[^\s'\"]+:[^\s'\"]+@[^\s'\"]+", "critical",
     "PostgreSQL connection string with credentials"),
    ("MySQL Connection", r"mysql://[^\s'\"]+:[^\s'\"]+@[^\s'\"]+", "critical",
     "MySQL connection string with credentials"),
    ("MongoDB Connection", r"mongodb(?:\+srv)?://[^\s'\"]+:[^\s'\"]+@[^\s'\"]+", "critical",
     "MongoDB connection string with credentials"),
    ("Redis Connection", r"redis://[^\s'\"]*:[^\s'\"]+@[^\s'\"]+", "high",
     "Redis connection string with credentials"),

    # Private Keys
    ("RSA Private Key", r"-----BEGIN RSA PRIVATE KEY-----", "critical",
     "RSA private key"),
    ("EC Private Key", r"-----BEGIN EC PRIVATE KEY-----", "critical",
     "EC private key"),
    ("DSA Private Key", r"-----BEGIN DSA PRIVATE KEY-----", "critical",
     "DSA private key"),
    ("PGP Private Key", r"-----BEGIN PGP PRIVATE KEY BLOCK-----", "critical",
     "PGP private key block"),
    ("Generic Private Key", r"-----BEGIN PRIVATE KEY-----", "critical",
     "Generic private key (PKCS#8)"),
    ("OpenSSH Private Key", r"-----BEGIN OPENSSH PRIVATE KEY-----", "critical",
     "OpenSSH private key"),

    # JWT
    ("JWT Token", r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", "high",
     "JSON Web Token (may contain sensitive claims)"),

    # npm
    ("npm Token", r"(?i)npm_[A-Za-z0-9]{36}", "critical",
     "npm access token"),
    ("npm Auth Token", r"//registry\.npmjs\.org/:_authToken=[^\s]+", "critical",
     "npm registry auth token in .npmrc"),

    # PyPI
    ("PyPI Token", r"pypi-[A-Za-z0-9_-]{50,}", "critical",
     "PyPI API token"),

    # Telegram
    ("Telegram Bot Token", r"[0-9]{8,10}:[A-Za-z0-9_-]{35}", "high",
     "Telegram bot API token"),

    # Discord
    ("Discord Bot Token", r"(?i)(?:discord|bot).*?['\"][A-Za-z0-9_-]{24}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27}['\"]", "high",
     "Discord bot token"),
    ("Discord Webhook", r"https://discord(?:app)?\.com/api/webhooks/[0-9]+/[A-Za-z0-9_-]+", "high",
     "Discord webhook URL"),

    # Heroku
    ("Heroku API Key", r"(?i)heroku.*?[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "high",
     "Heroku API key"),

    # Shopify
    ("Shopify Token", r"shpat_[a-fA-F0-9]{32}", "critical",
     "Shopify admin API token"),
    ("Shopify Shared Secret", r"shpss_[a-fA-F0-9]{32}", "critical",
     "Shopify shared secret"),

    # Datadog
    ("Datadog API Key", r"(?i)dd(?:og)?_?api_?key\s*[=:]\s*['\"]?[a-f0-9]{32}['\"]?", "high",
     "Datadog API key"),

    # OpenAI
    ("OpenAI API Key", r"sk-[A-Za-z0-9]{20}T3BlbkFJ[A-Za-z0-9]{20}", "critical",
     "OpenAI API key"),
    ("OpenAI Project Key", r"sk-proj-[A-Za-z0-9_-]{40,}", "critical",
     "OpenAI project API key"),

    # Anthropic
    ("Anthropic API Key", r"sk-ant-[A-Za-z0-9_-]{40,}", "critical",
     "Anthropic API key"),

    # Generic Patterns
    ("Hardcoded Password", r"(?i)(?:password|passwd|pwd)\s*[=:]\s*['\"][^'\"]{8,}['\"]", "high",
     "Hardcoded password in source code"),
    ("Hardcoded Secret", r"(?i)(?:secret|secret_key)\s*[=:]\s*['\"][^'\"]{8,}['\"]", "high",
     "Hardcoded secret in source code"),
    ("Hardcoded API Key", r"(?i)(?:api_key|apikey|api-key)\s*[=:]\s*['\"][^'\"]{8,}['\"]", "high",
     "Hardcoded API key in source code"),
    ("Hardcoded Token", r"(?i)(?:access_token|auth_token|bearer)\s*[=:]\s*['\"][^'\"]{8,}['\"]", "high",
     "Hardcoded token in source code"),
    ("Authorization Header", r"(?i)authorization['\"]?\s*[=:]\s*['\"]?Bearer\s+[A-Za-z0-9_.-]{20,}", "high",
     "Hardcoded Authorization Bearer token"),
    ("Basic Auth Header", r"(?i)authorization['\"]?\s*[=:]\s*['\"]?Basic\s+[A-Za-z0-9+/=]{20,}", "high",
     "Hardcoded Basic auth credentials"),

    # .env file patterns (unquoted values)
    ("Env Password", r"(?i)^(?:DB_PASSWORD|DATABASE_PASSWORD|MYSQL_PASSWORD|POSTGRES_PASSWORD|REDIS_PASSWORD|PASSWORD)\s*=\s*\S{6,}", "high",
     "Password in environment variable file"),
    ("Env Secret Key", r"(?i)^(?:SECRET_KEY|JWT_SECRET|SESSION_SECRET|ENCRYPTION_KEY|APP_SECRET|AUTH_SECRET)\s*=\s*\S{6,}", "high",
     "Secret key in environment variable file"),
    ("Env API Key", r"(?i)^(?:API_KEY|APIKEY|API_SECRET|APP_KEY|PRIVATE_KEY)\s*=\s*\S{6,}", "high",
     "API key in environment variable file"),
]

# Test/example paths are context only; a credential there remains sensitive.
TEST_INDICATORS = {
    "test", "tests", "spec", "specs", "mock", "mocks",
    "fake", "fakes", "fixture", "fixtures", "example", "examples",
    "sample", "samples", "demo", "demos", "dummy", "stub", "stubs", "seed",
}

def is_allowlisted(line: str, matched_text: str = "") -> bool:
    """Check if a match is a false positive.

    Args:
        line: The full line of code
        matched_text: The specific text that matched the secret pattern
    """
    # Evaluate only the detected value, never comments or another key on the line.
    # Broad line-level allowlists previously hid real credentials next to TODO.
    candidate = matched_text.strip()
    assignment = re.search(r"[=:]\s*['\"]?([^'\"\s]+)", candidate)
    if assignment:
        candidate = assignment.group(1)
    if re.fullmatch(r"pk_(?:live|test)_[A-Za-z0-9]{24,}", candidate):
        return True  # Intentionally public Stripe keys; permissions need separate review.
    return bool(re.fullmatch(
        r"(?:your[_-][A-Za-z0-9_-]+|(?:example|fake|dummy|sample|placeholder)[_-]"
        r"(?:key|secret|token|password|api)(?:[_-][A-Za-z0-9_-]+)?|"
        r"x{3,}|changeme|replace_me|insert_here)", candidate, re.IGNORECASE
    ))


def is_test_file(filepath: str, target_root: str = "") -> bool:
    """Check if the file is a test/example/fixture file.

    Uses the path relative to target_root to avoid false positives
    from parent directory names (e.g., /home/user/beta-test-app/).
    """
    # Use relative path if target_root is provided
    check_path = filepath
    if target_root:
        try:
            check_path = os.path.relpath(filepath, target_root)
        except ValueError:
            pass  # Different drive on Windows, use full path

    parts = check_path.lower().replace("\\", "/").split("/")
    for part in parts:
        segments = re.split(r"[-_./]", part)
        for segment in segments:
            if segment in TEST_INDICATORS:
                return True
    return False


def should_skip_file(filepath: Path) -> bool:
    """Determine if a file should be skipped."""
    name = filepath.name
    suffix = filepath.suffix.lower()

    # Do not follow a file link outside the user-authorized project.
    if filepath.is_symlink():
        return True

    if name in SKIP_FILES:
        return True
    if suffix in SKIP_EXTENSIONS:
        return True
    if name.endswith(".min.js") or name.endswith(".min.css"):
        return True

    # Check directory components
    parts = set(filepath.parts)
    if parts & SKIP_DIRS:
        return True

    # Skip large files
    try:
        if filepath.stat().st_size > MAX_FILE_SIZE_KB * 1024:
            return True
    except OSError:
        return True

    return False


def scan_file(filepath: Path, compiled_patterns: list, target_root: str = "") -> list:
    """Scan a single file for secrets."""
    findings = []

    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            for line_num, line in enumerate(f, 1):
                # Skip very long lines (likely minified/binary)
                if len(line) > MAX_LINE_LENGTH:
                    continue

                for name, pattern, severity, description in compiled_patterns:
                    match = pattern.search(line)
                    if match:
                        # Skip allowlisted patterns
                        if is_allowlisted(line, match.group(0)):
                            continue

                        # Test directories do not reduce a credential's capability.
                        actual_severity = severity

                        # Redact the entire line: adjacent values may be secrets too.
                        redacted = "[REDACTED: potential credential; inspect locally]"

                        findings.append({
                            "type": name,
                            "severity": actual_severity,
                            "file": str(filepath),
                            "line": line_num,
                            "description": description,
                            "evidence": redacted,
                        })
                        break  # One finding per line to avoid duplicates

    except (OSError, UnicodeDecodeError):
        findings.append({"type": "Unverified file read", "severity": "info",
                         "status": "NOT VERIFIED", "file": str(filepath), "line": 0,
                         "description": "File could not be inspected; no clean result is established",
                         "evidence": "Read failed; file contents and exception text omitted"})

    return findings


def check_gitignore(target_dir: Path) -> list:
    """Check if sensitive files are properly gitignored."""
    findings = []
    gitignore_path = target_dir / ".gitignore"

    if gitignore_path.is_symlink() or not gitignore_path.resolve().is_relative_to(target_dir.resolve()):
        return [{"type": "Unverified linked configuration", "severity": "info",
                 "file": str(gitignore_path), "line": 0,
                 "description": "Ignore rules were not inspected: linked configuration is outside audit scope",
                 "evidence": "Linked configuration skipped"}]

    sensitive_patterns = [".env", ".env.local", ".env.production",
                          "*.pem", "*.key", "*.p12", "*.pfx",
                          "credentials.json", "service-account.json"]

    if not gitignore_path.exists():
        findings.append({
            "type": "Missing .gitignore",
            "severity": "medium",
            "file": str(target_dir / ".gitignore"),
            "line": 0,
            "description": "No .gitignore file found — sensitive files may be committed",
            "evidence": "Missing .gitignore",
        })
        return findings

    try:
        gitignore_content = gitignore_path.read_text(encoding="utf-8")
        for pattern in sensitive_patterns:
            # Check for .env files existing but not gitignored
            if pattern == ".env":
                env_files = list(target_dir.glob(".env*"))
                env_files = [f for f in env_files if f.name != ".env.example"
                             and f.name != ".env.sample" and f.name != ".env.template"]
                if env_files and ".env" not in gitignore_content:
                    findings.append({
                        "type": ".env not gitignored",
                        "severity": "high",
                        "file": str(gitignore_path),
                        "line": 0,
                        "description": f".env files exist ({', '.join(f.name for f in env_files)}) but .env is not in .gitignore",
                        "evidence": "Missing .env in .gitignore",
                    })
    except OSError:
        findings.append({"type": "Unverified ignore rules", "severity": "info",
                         "status": "NOT VERIFIED", "file": str(gitignore_path), "line": 0,
                         "description": "Ignore configuration could not be read",
                         "evidence": "Read failed; contents omitted"})

    return findings


def scan_directory(target_dir: Path) -> list:
    """Scan all files in a directory for secrets."""
    compiled = [(name, re.compile(pattern), severity, desc)
                for name, pattern, severity, desc in PATTERNS]

    findings = []
    file_count = 0
    skipped_count = 0

    for root, dirs, files in os.walk(target_dir):
        # Include hidden configuration, exclude generated/VCS and linked directories.
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS
                   and not (Path(root) / d).is_symlink()
                   and (Path(root) / d).resolve().is_relative_to(target_dir.resolve())]

        for filename in files:
            filepath = Path(root) / filename

            if (should_skip_file(filepath)
                    or not filepath.resolve().is_relative_to(target_dir.resolve())):
                skipped_count += 1
                continue

            file_count += 1
            findings.extend(scan_file(filepath, compiled, str(target_dir)))

    # Also check .gitignore coverage
    findings.extend(check_gitignore(target_dir))

    return findings, file_count, skipped_count


def main():
    args = sys.argv[1:]

    if not args:
        print(json.dumps({"error": "Usage: scan_secrets.py <target_dir> | --staged-only"}))
        sys.exit(1)

    output_mode = "json"
    staged_only = False
    target_dir = None

    for arg in args:
        if arg == "--staged-only":
            staged_only = True
        elif arg == "--summary":
            output_mode = "summary"
        elif arg == "--json":
            output_mode = "json"
        else:
            target_dir = arg

    if staged_only:
        # Legacy mode read working-tree files, not index blobs, and hid Git errors.
        print(json.dumps({"error": "Staged-index scanning is unsupported; no staged files verified",
                          "status": "NOT VERIFIED"}))
        sys.exit(2)

    if not target_dir:
        print(json.dumps({"error": "No target directory specified"}))
        sys.exit(1)

    target = Path(target_dir).resolve()
    if not target.is_dir():
        print(json.dumps({"error": f"Not a directory: {target}"}))
        sys.exit(1)

    findings, file_count, skipped_count = scan_directory(target)

    if output_mode == "summary":
        severity_counts = {}
        for f in findings:
            severity_counts[f["severity"]] = severity_counts.get(f["severity"], 0) + 1
        print(f"Scanned {file_count} files ({skipped_count} skipped)")
        print(f"Found {len(findings)} potential secret(s)")
        for sev in ["critical", "high", "medium", "low"]:
            if sev in severity_counts:
                print(f"  {sev.upper()}: {severity_counts[sev]}")
        if findings:
            sys.exit(1)
    else:
        result = {
            "findings": findings,
            "metadata": {
                "files_scanned": file_count,
                "files_skipped": skipped_count,
                "total_findings": len(findings),
            }
        }
        print(json.dumps(result, indent=2))
        if findings:
            sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
