# Round 2 findings: sk-cj7

Standing rules of your brief still apply. Report to ~/dev/utils/skills/builds/sk-cj7/report-r2.md and send its path.

Finding (Important, Risk): your report shows the records selector picks up gate-fail logs automatically (sync-main.py local_records). Gate output can hold local paths, host names and work repo names, and records pull requests here are public. A failed-gate log is a local diagnostic, not a record.

Fix: in skills/dispatch/scripts/sync-main.py, make `managed` exclude builds/<ticket>/gate-fail-<n>.log (the same way it excludes builds/<ticket>/evidence), with a test in its existing test file: a gate-fail log beside a report is not selected, the report is. Nothing else changes. sync-main.py is now in scope for this one change.

Done when: the new test passes; scripts/check.py and both unittest discovers (python3 and uv run --python 3.9 --no-project) pass; one more commit on the branch.
