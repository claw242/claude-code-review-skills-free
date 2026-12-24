#!/usr/bin/env python3
"""Collect the git facts needed for an end-of-session report. Standard library only.

Usage: wrap_up_facts.py [--since "2 hours ago"] [--json]
Prints facts only (branch, changes, recent commits). It never judges the work.
Works outside a git repository: it then says so and exits with code 0.
"""
import json
import subprocess
import sys


def git(*args, strip=True):
    try:
        out = subprocess.run(["git"] + list(args), capture_output=True, text=True, check=True)
        return out.stdout.strip() if strip else out.stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def collect(since="8 hours ago"):
    if git("rev-parse", "--is-inside-work-tree") != "true":
        return {"git": False}
    status = git("status", "--porcelain", strip=False) or ""
    staged, modified, untracked = [], [], []
    for line in status.splitlines():
        code, name = line[:2], line[3:]
        if code == "??":
            untracked.append(name)
        else:
            if code[0] not in (" ", "?"):
                staged.append(name)
            if code[1] not in (" ", "?"):
                modified.append(name)
    commits = git("log", "--since=" + since, "--pretty=format:%h %s") or ""
    return {
        "git": True,
        "branch": git("rev-parse", "--abbrev-ref", "HEAD") or "(detached)",
        "staged": staged,
        "modified": modified,
        "untracked": untracked,
        "recent_commits": [c for c in commits.splitlines() if c],
        "diff_stat": git("diff", "--stat", "HEAD") or "",
    }


def to_markdown(facts):
    if not facts.get("git"):
        return "Not a git repository: report from the conversation only."
    lines = ["Branch: %s" % facts["branch"], ""]
    for title, key in (("Staged", "staged"), ("Modified, not staged", "modified"), ("Untracked", "untracked")):
        lines.append("%s (%d):" % (title, len(facts[key])))
        lines.extend("  - " + n for n in facts[key])
    lines.append("")
    lines.append("Commits in the window (%d):" % len(facts["recent_commits"]))
    lines.extend("  - " + c for c in facts["recent_commits"])
    if facts["diff_stat"]:
        lines += ["", "Diff stat against HEAD:", facts["diff_stat"]]
    return "\n".join(lines)


def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    since = "8 hours ago"
    if "--since" in argv:
        i = argv.index("--since")
        if i + 1 < len(argv):
            since = argv[i + 1]
    facts = collect(since)
    print(json.dumps(facts, indent=2) if "--json" in argv else to_markdown(facts))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
