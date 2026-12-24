#!/usr/bin/env python3
"""Scan files or the staged git diff for likely secrets. Standard library only.

Usage:
  scan_leaks.py --staged          scan lines added in the staged diff
  scan_leaks.py PATH [PATH ...]   scan files or folders
Exit code: 0 = nothing found, 1 = findings, 2 = usage or git error.
Findings never print the full secret: only the first 4 characters are shown.
"""
import os
import re
import subprocess
import sys

RULES = [
    ("aws-access-key", "high", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", "high", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("slack-token", "high", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("stripe-live-key", "high", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}\b")),
    ("private-key-block", "high", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY")),
    ("anthropic-or-openai-key", "high", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{32,}\b")),
    (
        "generic-assignment",
        "medium",
        re.compile(
            r"""(?i)[\w-]*(?:api[_-]?key|secret|token|passwd|password)[\w-]*\s*[:=]\s*["']([^"'\s]{8,})["']"""
        ),
    ),
]
PLACEHOLDER = re.compile(r"(?i)(example|changeme|placeholder|your[_-]|<.*>|xxx|\*{3}|dummy|test)")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}
MAX_BYTES = 1_000_000


def mask(value):
    return value[:4] + "..." if len(value) > 4 else "..."


def scan_text(text, label="<text>", first_line=1):
    """Return a list of findings (dicts) for one block of text."""
    findings = []
    for offset, line in enumerate(text.splitlines()):
        for rule_id, severity, pattern in RULES:
            m = pattern.search(line)
            if not m:
                continue
            secret = m.group(1) if m.groups() else m.group(0)
            if rule_id == "generic-assignment" and PLACEHOLDER.search(secret):
                continue
            findings.append(
                {
                    "file": label,
                    "line": first_line + offset,
                    "rule": rule_id,
                    "severity": severity,
                    "preview": mask(secret),
                }
            )
            break
    return findings


def iter_files(paths):
    for path in paths:
        if os.path.isfile(path):
            yield path
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for name in files:
                    yield os.path.join(root, name)


def scan_paths(paths):
    findings = []
    for path in iter_files(paths):
        try:
            if os.path.getsize(path) > MAX_BYTES:
                continue
            with open(path, "rb") as fh:
                raw = fh.read()
            if b"\0" in raw:
                continue
            findings.extend(scan_text(raw.decode("utf-8", "replace"), path))
        except OSError:
            continue
    return findings


def scan_staged_diff(diff_text):
    """Scan only the lines added by a unified diff."""
    findings = []
    current = "<unknown>"
    line_no = 0
    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            line_no = int(m.group(1)) - 1 if m else 0
        elif line.startswith("+") and not line.startswith("+++"):
            line_no += 1
            findings.extend(scan_text(line[1:], current, line_no))
        elif not line.startswith("-"):
            line_no += 1
    return findings


def format_findings(findings):
    if not findings:
        return "No likely secrets found."
    rows = ["%s:%d  [%s] %s  (starts with %s)" % (f["file"], f["line"], f["severity"], f["rule"], f["preview"]) for f in findings]
    return "\n".join(rows)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    if argv[0] == "--staged":
        try:
            diff = subprocess.run(
                ["git", "diff", "--cached", "--unified=0", "--no-color"],
                capture_output=True, text=True, check=True,
            ).stdout
        except (OSError, subprocess.CalledProcessError) as exc:
            print("git error: %s" % exc)
            return 2
        findings = scan_staged_diff(diff)
    else:
        findings = scan_paths(argv)
    print(format_findings(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
