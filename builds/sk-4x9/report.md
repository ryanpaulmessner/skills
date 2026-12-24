## Summary

```text
Before: live verdict → approval; private receipt → queue order
After:  live verdict → approval + approved_at → queue order and post-gate recheck
```

`approved` and `hand-over` accept both old and new docket verdicts. Only the queue requires a timestamp. All three refuse malformed timestamps and unknown fields on approved verdicts.

## Evidence

- **Before:** `test_approved_optional_timestamp` failed five subcases. Without receipt fixtures, the queue still tried to open a private file.
- **After:** The CLI accepted absent, null and nanosecond timestamps outside the queue. The queue listed PR 2 before PR 1 by one nanosecond, using three live lookups for three PRs. Missing, null and malformed times named the affected URL. Revocation or reapproval during gates suppressed all merge commands.
- `git grep -n 'docket/approvals' -- skills` found no matches. `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 440 tests passed in 279.148s.
- `docket check`: valid, no errors; unrelated sk-s2a warning. Live `pull show` for skills PR 146 returned `approved_at: null` with reason `closed`. Approved cases used fake docket; no live merge attempted.

## Merge Danger

**Door:** Two-way. No persistent data changes. Revert the queue commit alone to retain verdict compatibility.

**Blast Radius:** Dispatch. Older docket versions without `approved_at` cannot order approved builds. Standalone approval checks still work.

## Review notes

Reviewed 5aeb780 and b37daf7 against 3032fae438050b2442de2150925a56bfb1faa67f.

- Standards: no findings. Queue transitions unchanged; one parser handles both callers.
- Spec: no gaps. The receipt references in closeout.md concern gate results, not approval times.
- Risk: no open findings. CLI tests verify strict approval checks and a fresh timestamp comparison before printing commands. Python 3.9 verification belongs to publication.
- No scratch terminals started.