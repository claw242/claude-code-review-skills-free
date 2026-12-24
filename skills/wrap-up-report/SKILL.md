---
name: wrap-up-report
description: Write an honest end-of-session report from git facts and the conversation: what changed, what was verified, what is left, what to do next. Use when the user says "wrap up", "session report", "summarize what we did", or when a long task ends.
allowed-tools: Read, Grep, Glob, Bash(python3 .claude/skills/wrap-up-report/scripts/:*), Bash(python3 ~/.claude/skills/wrap-up-report/scripts/:*), Bash(git status:*), Bash(git diff:*), Bash(git log:*)
---

# Session report

The goal is a report a tired person can trust the next morning. Facts first, claims only with evidence.

## Steps
Script location: commands below use the project path `.claude/skills/`. If the skill is installed in `~/.claude/skills/` instead, use that folder (the script sits next to this file).

1. Gather facts:
   `python3 .claude/skills/wrap-up-report/scripts/wrap_up_facts.py --since "8 hours ago"`
   Use `--json` for a machine-readable version. Outside a git repository the script says so; then work from the conversation only and say that.
2. Separate three states for every item: **done and verified**, **done but not verified**, **not done**. A test you did not run in this session is "not verified".
3. List every file changed and why in one line each. Include untracked files you created.
4. List what you decided without asking (a name, a trade-off, a skipped step) so the user can overrule it.
5. List what blocked you and what you tried.
6. End with the next 1 to 3 actions, the first one small and concrete.

## Output
```
Session report - <branch> - <date>

Done and verified
- <item> - evidence: <command and result>

Done, not verified
- <item> - why not verified

Not done
- <item> - reason

Files touched
- <path> - <why>

Decisions I made alone
- <decision> - easy to undo? <yes/no>

Next
1. <first action>
```

## Rules
- No "should work" or "probably fine". State what was checked, or say it was not.
- Do not hide failures: a failing test stays in the report with its error line.
- Do not pad. Ten honest lines beat a page of summary.
- Answer in the language of the user's request.

See `examples/example-report.md`.
