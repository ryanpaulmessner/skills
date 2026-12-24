## Summary

Other tools can now read a ticket's owner instructions as JSON instead of copying `instruct.py`'s note format. Foreman copied that regular expression to verify a resume; it can switch to this command.

```diff
 instruct.py status <id>              → one instruction: status, id, ticket, evidence (unchanged)
+instruct.py status <ticket> --json   → every instruction on the ticket, in note order:
+  [{id, kind, status, round, terminal, order, binding}]   (round, terminal, binding null for non-stops)
```

Tickets: sk-xr6.80

## Evidence

- **Before:** `status <ticket> --json` failed with `unrecognized arguments: --json`.
- **After:** a ticket with a stop, a prose resume and an ordinary instruction prints all three in order with the seven fields; a prose resume reports `kind: ordinary`, as `pending` and go-state classify it today. A stop's `binding` is true, then false once a later resume is done. A ticket without instructions prints `[]`; the text output of `status <id>` is unchanged. 14 instruct tests pass.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** `instruct.py status`

Read-only; no notes, holds or docket writes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
