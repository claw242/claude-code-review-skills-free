"""Tests for the two free skills. Run from the repository root:
python3 -m unittest discover -s tests -v
Fake secrets are built at run time, never stored in a file.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SECRETS = os.path.join(ROOT, "skills", "leak-check", "scripts")
SESSION = os.path.join(ROOT, "skills", "wrap-up-report", "scripts")
sys.path.insert(0, SECRETS)
sys.path.insert(0, SESSION)

import scan_leaks  # noqa: E402


def git(cwd, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
    subprocess.run(["git"] + list(args), cwd=cwd, check=True, capture_output=True, env=env)


class FreeSkills(unittest.TestCase):
    def test_skill_files_have_front_matter(self):
        for name in ("wrap-up-report", "leak-check"):
            text = open(os.path.join(ROOT, "skills", name, "SKILL.md"), encoding="utf-8").read()
            self.assertTrue(text.startswith("---\nname: %s\n" % name))
            self.assertIn("\ndescription: ", text)
            self.assertIn("\nallowed-tools: ", text)

    def test_scanner_finds_runtime_built_token_and_hides_it(self):
        token = "gh" + "p_" + "a" * 36
        findings = scan_leaks.scan_text('x = "%s"' % token)
        self.assertEqual([f["rule"] for f in findings], ["github-token"])
        self.assertNotIn(token, scan_leaks.format_findings(findings))

    def test_scanner_ignores_placeholders(self):
        self.assertEqual(scan_leaks.scan_text('pass' + 'word = "changeme-please"'), [])

    def test_scanner_flags_prefixed_names(self):
        self.assertEqual(len(scan_leaks.scan_text('db_' + 'pass' + 'word = "k8Jd92nsLq1x"')), 1)

    def test_scanner_cli_exit_codes(self):
        script = os.path.join(SECRETS, "scan_leaks.py")
        with tempfile.TemporaryDirectory() as tmp:
            clean = os.path.join(tmp, "a.txt")
            open(clean, "w").write("hello\n")
            self.assertEqual(subprocess.run([sys.executable, script, clean], capture_output=True).returncode, 0)
            dirty = os.path.join(tmp, "b.txt")
            open(dirty, "w").write("-----BEGIN " + "RSA PRIVATE" + " KEY-----\n")
            self.assertEqual(subprocess.run([sys.executable, script, dirty], capture_output=True).returncode, 1)

    def test_wrap_up_facts_in_git_repo(self):
        script = os.path.join(SESSION, "wrap_up_facts.py")
        with tempfile.TemporaryDirectory() as tmp:
            git(tmp, "init", "-q")
            open(os.path.join(tmp, "a.txt"), "w").write("1\n")
            git(tmp, "add", ".")
            git(tmp, "commit", "-q", "-m", "first commit")
            open(os.path.join(tmp, "a.txt"), "w").write("2\n")
            open(os.path.join(tmp, "new.txt"), "w").write("x\n")
            out = subprocess.run([sys.executable, script, "--json"], cwd=tmp, capture_output=True, text=True).stdout
            facts = json.loads(out)
            self.assertEqual(facts["modified"], ["a.txt"])
            self.assertEqual(facts["untracked"], ["new.txt"])

    def test_wrap_up_facts_outside_git(self):
        script = os.path.join(SESSION, "wrap_up_facts.py")
        with tempfile.TemporaryDirectory() as tmp:
            out = subprocess.run([sys.executable, script], cwd=tmp, capture_output=True, text=True).stdout
            self.assertIn("Not a git repository", out)


if __name__ == "__main__":
    unittest.main()
