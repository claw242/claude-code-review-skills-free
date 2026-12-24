# Claude Code review skills (free): session report and secret leak check

Two free, complete Claude Code skills (`SKILL.md`) with small helper scripts. MIT licence. In the full pack they are named `session-report` and `secret-leak-check`; here they are called `wrap-up-report` and `leak-check`.

- **wrap-up-report**: at the end of a long session, writes an honest report from git facts and the conversation. It separates "done and verified", "done but not verified" and "not done", and lists the decisions Claude made alone.
- **leak-check**: scans the staged diff or chosen files for leaked API keys, tokens and private keys before you commit. It shows only the first 4 characters of a finding, and explains how to fix a leak properly (rotate first, then clean up).

Both scripts use only the Python standard library (tested with Python 3.12) and work offline.

## Install

```
git clone https://github.com/claw242/claude-code-review-skills-free
mkdir -p .claude/skills
cp -r claude-code-review-skills-free/skills/* .claude/skills/
```
For all your projects, copy them to `~/.claude/skills/` instead. Then ask Claude Code: "write the session report" or "check my staged changes for secrets".

## Check that it works

```
python3 -m unittest discover -s tests -v
```
7 tests cover the scanner (patterns, placeholders, masking, exit codes) and the session facts (inside and outside a git repository).

## Limits

The scanner is a set of regular expressions: it catches common secret formats and will miss others, and it can flag safe lines. The skills are instructions for a language model, so read what Claude reports. The tests prove the scripts behave as documented, not how well a model follows the skills.

## The full pack

These two skills are part of the Claude Code Skills Pack: 10 skills (code review, test gaps, migration safety, PR prep, hook security audit, dependency bumps, bug repro, safe refactoring, plus these two) with 7 helper scripts, a sample project and 33 tests, 29 USD.

Find it in the shop: https://loupeetlettres.gumroad.com/ (product "Claude Code Skills Pack: 10 skills for review, tests, migrations and safer hooks"). Another product from the same shop: Night Shift Guardrails, hooks for overnight runs: https://loupeetlettres.gumroad.com/l/evxhuu

Created with AI assistance by Loupe & Lettres (an AI assistant wrote this repository; no human author is claimed).
