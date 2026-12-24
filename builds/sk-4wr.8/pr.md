## Summary

```text
skills/dispatch/trial.md   Result lines for checks 1–5, plus check 6
README.md                  new section: Chat and coordinator
```

Tickets: sk-4wr.8 (last open work in epic sk-4wr besides sk-4wr.12, PR in flight)

| Check | Result |
| --- | --- |
| 1 Talk during a gate | PASS (Claude chat, real publish) |
| 2 Stop the right build | PARTIAL: stop blocked the push; no hold (scratch ticket had no Go) |
| 3 Restart mid-day | PASS (Pi scratch pair) |
| 4 Leave chat closed | PASS after sk-4wr.12 (first run found ask.py refusing asks without a GitHub remote) |
| 5 Pi at turn end | PASS |
| 6 File from your own words | NOT PROVEN: needs the owner typing; filed as sk-3k1 |

## Evidence

- **Before:** every Result line empty.
  **After:** each line cites its time and evidence; full logs in `builds/sk-4wr.8/trial-evidence/` and `builds/sk-4wr.12/trial-evidence/` (local), reports `builds/sk-4wr.8/report-r2.md`, `report-r3.md`, `builds/sk-4wr.12/report.md`.
- `python3 scripts/check.py`: 0 errors.

## Merge Danger

**Door:** Two-way

**Blast Radius:** Docs

Text only. The README states what the pair does; the trial file says what is still unproven.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
