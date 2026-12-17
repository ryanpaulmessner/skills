## Summary

The coordinator's board check accepts docket's coming Go-queue state `in_review` (a ticket whose pull request is open, with no build terminal). Docket is holding its change (docket-m2k, already approved) until this is merged.

```diff
 go-state.py, reading `docket ready --go --json`
-  pickup in_review   → exit 1 "unknown pickup" (the whole board reads as unknown)
+  pickup in_review   → accounted: no work, no attention, not unreported

 dispatch SKILL.md wake checklist, go-queue.md Final check
+  in_review: its open pull request is the ask; launch nothing, add no hold
```

## Evidence

- **Before:** new test `test_in_review_pickup_is_accounted_not_work` failed with the unknown-pickup error.
  **After:** it passes; the board reads empty for a ticket that only awaits Approve.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 229 tests OK; `python3 scripts/check.py` → 0 errors; dispatch SKILL.md 7,547 bytes.

**Not verified:** a real `in_review` row; the installed docket does not emit it yet. The first one will appear when docket-m2k is installed and a pull request of ours is open.

## Merge Danger

**Door:** two-way

**Blast Radius:** board check

Harmless before docket's change is installed: today's docket never emits the value.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
