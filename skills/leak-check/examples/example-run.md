# Example run

Command: `python3 scripts/scan_leaks.py --staged`

Output:
```
config/settings.py:12  [high] github-token  (preview: 4 characters only)
app/payments.py:40  [medium] generic-assignment  (preview: 4 characters only)
```

Review:
- `config/settings.py:12`: a real-looking GitHub token. Revoke it in the GitHub settings now, then load it from `GITHUB_TOKEN`. Removing the line is not enough: it is in the staged diff and, if pushed, in history.
- `app/payments.py:40`: a hard-coded password-style assignment inside a test helper. It is a test value for a local fake server. Make the value an obvious placeholder such as `dummy-value` (the scanner skips values containing words like dummy, example or changeme), or keep it and accept the warning.
- Other risky files: `.env` is untracked and not in `.gitignore`. Add `.env` to `.gitignore`.
- Do now: revoke the token, move it to the environment, add `.env` to `.gitignore`, unstage the file, scan again.
- Not checked: earlier commits and other branches.
