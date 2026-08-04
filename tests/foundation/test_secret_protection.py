"""
Foundation Test: Secret Protection
Scans tracked Step 12 files for secret-like patterns.
Reports file paths and pattern categories only — never prints suspected values.
"""
import pathlib
import re

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent

# Files introduced or modified in Step 12 that should be secret-free
FILES_TO_SCAN = [
    "package.json",
    "pnpm-workspace.yaml",
    ".node-version",
    ".python-version",
    "services/sovereign-backend/pyproject.toml",
    "scripts/bootstrap.py",
    ".env.example",
    ".env.test.example",
    "pnpm-lock.yaml",
]

# Patterns that indicate real secrets (not policy documentation)
SECRET_PATTERNS = [
    # npm/PyPI tokens
    (r'(?:npm_)[A-Za-z0-9]{20,}', "npm token"),
    (r'(?:pypi-)[A-Za-z0-9_-]{20,}', "PyPI token"),
    # OpenAI-style keys
    (r'sk-[A-Za-z0-9]{20,}', "OpenAI-style API key"),
    # GitHub tokens
    (r'ghp_[A-Za-z0-9]{36,}', "GitHub personal access token"),
    (r'ghs_[A-Za-z0-9]{36,}', "GitHub service token"),
    # Generic credential assignments with actual values
    (r'(?i)(?:api[_-]?key|access_token|secret_key|client_secret|'
     r'private_key|password|bearer)\s*[=:]\s*["\']?[A-Za-z0-9+/]{16,}["\']?',
     "credential-shaped assignment"),
    # PEM blocks
    (r'-----BEGIN\s+(?:RSA\s+)?PRIVATE\s+KEY-----', "PEM private key block"),
    # Registry tokens in URLs
    (r'https?://[A-Za-z0-9._-]+:[A-Za-z0-9._-]{8,}@', "credential-bearing URL"),
    # Basic auth in URLs
    (r'//:[^@]+@', "basic-auth URL"),
]

# Policy-document exception: these words are acceptable in documentation context
DOCUMENTATION_EXCEPTIONS = {
    "scripts/bootstrap.py": [
        r'api[_-]?key',  # used in redact() pattern matching logic
        r'bearer\s+\[A-Za-z',  # used as a regex pattern string
    ],
}


def _is_documentation_context(content, match_start, filepath):
    """Check if a match is inside a documentation/policy string."""
    exceptions = DOCUMENTATION_EXCEPTIONS.get(filepath, [])
    # Look at surrounding context — if it's inside a regex string or comment
    line_start = content.rfind('\n', 0, match_start) + 1
    line = content[line_start:content.find('\n', match_start)]
    line = line.strip()
    # If it's a comment, docstring, or raw string pattern, it's OK
    if line.startswith('#') or '"""' in line or "'''" in line:
        return True
    for exc_pattern in exceptions:
        if re.search(exc_pattern, line, re.IGNORECASE):
            return True
    return False


def test_no_secrets_in_step12_files():
    """Scan Step 12 files for secret-like patterns."""
    violations = []
    for rel_path in FILES_TO_SCAN:
        p = REPO_ROOT / rel_path
        if not p.exists():
            continue
        try:
            content = p.read_text(encoding="utf-8")
        except Exception:
            continue

        for pattern, label in SECRET_PATTERNS:
            for match in re.finditer(pattern, content):
                if not _is_documentation_context(content, match.start(), rel_path):
                    violations.append((rel_path, label))
                    break  # one finding per file per pattern type is enough

    if violations:
        messages = [f"  {path}: {label}" for path, label in violations]
        assert False, (
            "Secret-like patterns found (values redacted):\n" + "\n".join(messages)
        )


def test_no_real_env_file_tracked():
    """Verify real .env files are not tracked by Git."""
    import subprocess
    result = subprocess.run(
        ["git", "ls-files", ".env"],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        shell=False,
    )
    assert result.stdout.strip() == "", (
        ".env must not be tracked by Git"
    )


def test_env_example_has_no_real_values():
    """Verify .env.example has no real secret values (empty path/token fields)."""
    env_example = REPO_ROOT / ".env.example"
    if not env_example.exists():
        return
    content = env_example.read_text(encoding="utf-8")
    for line in content.splitlines():
        line = line.strip()
        if line.startswith("#") or not line:
            continue
        if "=" in line:
            _, _, value = line.partition("=")
            value = value.strip()
            # All path and token fields should be empty in example
            if any(keyword in line.upper() for keyword in
                   ["API_KEY", "TOKEN", "SECRET", "PASSWORD", "CREDENTIAL"]):
                assert value == "" or value.startswith("#"), (
                    f".env.example must not have a real value for: {line.split('=')[0]}"
                )


def test_pnpm_lockfile_no_credentials():
    """Verify pnpm lockfile contains no credential-bearing registry URLs."""
    lockfile = REPO_ROOT / "pnpm-lock.yaml"
    if not lockfile.exists():
        return
    content = lockfile.read_text(encoding="utf-8")
    assert "://" + ":" not in content or "@" not in content, (
        "pnpm-lock.yaml must not contain credential-bearing URLs"
    )
    # Check for auth token patterns
    assert "_authToken" not in content, (
        "pnpm-lock.yaml must not contain authentication tokens"
    )


def test_uv_lockfile_no_credentials():
    """Verify uv lockfile contains no credential-bearing URLs."""
    lockfile = REPO_ROOT / "services" / "sovereign-backend" / "uv.lock"
    if not lockfile.exists():
        return
    content = lockfile.read_text(encoding="utf-8")
    # No private index URLs with credentials
    assert not re.search(r'https?://[^/]+:[^@]+@', content), (
        "uv.lock must not contain credential-bearing URLs"
    )
