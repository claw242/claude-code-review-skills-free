---
name: leak-check
description: Scan staged changes or files for leaked API keys, tokens and private keys before a commit or push, and explain how to fix a leak properly. Use before committing, when the user says "check for secrets", or after a suspicious paste.
allowed-tools: Read, Grep, Glob, Bash(python3 .claude/skills/leak-check/scripts/:*), Bash(python3 ~/.claude/skills/leak-check/scripts/:*), Bash(git diff:*), Bash(git status:*), Bash(git log:*)
---

# Secret leak check

## Steps
Script location: commands below use the project path `.claude/skills/`. If the skill is installed in `~/.claude/skills/` instead, use that folder (the script sits next to this file).

1. Scan what is about to leave the machine:
   - Staged changes only: `python3 .claude/skills/leak-check/scripts/scan_leaks.py --staged`
   - Files or folders: `python3 .claude/skills/leak-check/scripts/scan_leaks.py src config`
   The scanner knows cloud keys, GitHub, Slack and Stripe tokens, model API keys, private key blocks and `password = "..."` style assignments. It prints only the first four characters of a finding, never the whole value. Exit code 1 means something was found.
2. Look beyond the patterns: `.env` files, `*.pem`, `credentials.json`, `id_rsa`, database dumps, notebooks with outputs, test fixtures with real data. Check `git status` for files that should be in `.gitignore`.
3. Judge each finding: real secret, test value, or documentation example? Say which and why. Do not assume a false positive without reading the line.

## If a secret was found
1. **Revoke or rotate it first.** Removing it from the code does not make it safe: assume anyone who could read it has it.
2. Replace it with an environment variable or a secrets manager reference. Add a `.env.example` with fake values.
3. Add the file to `.gitignore` if it holds secrets by design.
4. If it is already committed: rotation is still the fix. Rewriting history (`git filter-repo`) is optional cleanup and must be done by the user, with a force push they approve. Never run a history rewrite or a force push yourself.
5. If it was pushed to a public place, tell the user plainly that it must be treated as public.

## Output
```
Scanned: <staged | paths>
Findings:
- file:line [rule] starts with xxxx - <real | test value | example> - <action>
Other risky files: <list or none>
Do now: <rotate / move to env / ignore file>
Not checked: <history, other branches, binary files>
```
Never print a full secret in your answer, in a commit message or in a file.

See `examples/example-run.md`.
