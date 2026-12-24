# Example report

Session report - fix-invoice-lookup - 2026-12-07

Done and verified
- Parameterized the query in `find_invoices` - evidence: `python3 -m unittest discover -s tests` -> 5 tests, OK.
- Added a hostile-input test - evidence: it fails on the old code (checked by reverting) and passes now.

Done, not verified
- Updated the README example - I did not run it.

Not done
- Other modules may build SQL by string formatting. I searched `src/` only; `scripts/` was not searched.

Files touched
- src/billing.py - bound parameter in the query
- tests/test_billing.py - two new tests

Decisions I made alone
- Kept the function name and signature, so no caller changes. Easy to undo: yes.

Next
1. Search `scripts/` and `jobs/` for `% ` or f-string SQL.
