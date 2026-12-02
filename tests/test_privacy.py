"""Nothing private may be committed: no keys or tokens, no email addresses, no home-folder paths.

The rules are generic on purpose, so this file itself names nothing private.
"""

import re
import subprocess

from tests.helpers import ROOT

TEXT_SUFFIXES = {".html", ".md", ".json", ".py", ".js", ".css", ".txt", ".yml", ".yaml", ".toml", ".sh", ""}

SECRET_PATTERNS = {
    "Anthropic API key": r"sk-ant-[A-Za-z0-9_\-]{20,}",
    "OpenAI-style key": r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}",
    "GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{30,}",
    "AWS access key": r"\bAKIA[0-9A-Z]{16}\b",
    "Google API key": r"\bAIza[0-9A-Za-z_\-]{35}\b",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{20,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "bearer token": r"\bBearer\s+[A-Za-z0-9._\-]{20,}",
}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ALLOWED_EMAIL = re.compile(r"@(?:[a-z0-9-]+\.)*(?:example\.(?:com|org|net)|example|test|invalid)$|^noreply@")
HOME_PATH = re.compile(r"(?:/Users/|/home/)([A-Za-z0-9._-]+)")
ALLOWED_HOMES = {"runner", "you", "user", "username"}


def _repo_files():
    """Files git would commit (tracked, or untracked but not ignored)."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    return [ROOT / f for f in out if (ROOT / f).suffix in TEXT_SUFFIXES and (ROOT / f).exists()]


def _read(path):
    return path.read_text(encoding="utf-8", errors="ignore")


def test_no_secrets():
    hits = [
        f"{f.relative_to(ROOT)}: {name}"
        for f in _repo_files()
        for name, pattern in SECRET_PATTERNS.items()
        if re.search(pattern, _read(f))
    ]
    assert not hits, "\n".join(hits)


def test_no_real_email_addresses():
    hits = {
        f"{f.relative_to(ROOT)}: {email}"
        for f in _repo_files()
        for email in EMAIL.findall(_read(f))
        if not ALLOWED_EMAIL.search(email.lower())
    }
    assert not hits, "\n".join(sorted(hits))


def test_no_home_folder_paths():
    hits = {
        f"{f.relative_to(ROOT)}: {m.group(0)}"
        for f in _repo_files()
        for m in HOME_PATH.finditer(_read(f))
        if m.group(1) not in ALLOWED_HOMES
    }
    assert not hits, "\n".join(sorted(hits))


def test_no_environment_files_committed():
    names = {f.name for f in _repo_files()}
    assert not {n for n in names if n == ".env" or n.startswith(".env.")}, "environment files must not be committed"
