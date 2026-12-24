## Summary

When you abandon a build through docket's **Abandon this build?** confirmation, the coordinator's wake read now lists it, and the coordinator can retire the build and record that it did. Before, the factory's owner-abandon row (row 34) had no trusted fact to fire on, and nothing may be inferred from free text.

```diff
 go-state.py --grants
+  pending_abandons: docket instruction list --json rows with kind abandon, state pending,
+    whose build (brief, terminal) is the ticket's current build; board → work
+  earlier builds, stale/handled rows, ordinary confirmations, note text: never listed
+  older docket without `instruction`: no rows; unreadable list: exit 1 (unknown)
 instruct.py
+  abandon-outcome <ticket> <question-id> --acceptance … --detail …
+    re-read; same id, build, acceptance still pending → docket instruction outcome
 factory.yaml row 34: source is the typed record; guard is matching ticket and current build, not handled
 go-queue.md: re-read → retire --keep '<reason>' --abandon → verify → abandon-outcome
```

Tickets: sk-xr6.65

## Evidence

- **Before:** a pending abandon row for the current build left the board empty (exit 4).
- **After:** it is listed with kind `abandon` and the board is `work`. Rows for an earlier brief or terminal, a restarted terminal, stale or handled rows, an ordinary confirmation and note text are not. `abandon-outcome` refuses before the outcome call when the row is no longer the same pending record, and records it when it is. 109 go-state, instruct and harness tests pass.
- **This machine:** with docket main ee315abd (docket-nwi.40) installed, `docket instruction list --json` returns `[]`, and the branch's `go-state.py --grants`, run from the main checkout, exits 0 with no pending abandons.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** every coordinator's `go-state.py` wake read

go-state now also runs `docket instruction list --json`; a failure of that read makes the wake read unknown.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
