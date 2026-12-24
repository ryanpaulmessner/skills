## Summary

`instruct.py status <ticket> --json` now shows where each instruction was created, so a reader can tell whether a resume came after its stop finished. Foreman's adoption build (fm-0v5.23) found that a resume created before its stop's done outcome printed the same JSON as one created after, so Foreman's resume guard couldn't use this command.

```diff
 instruct.py status <ticket> --json
   [{id, kind, status, round, terminal, order, binding}]
+  created_order: zero-based index of the row's creation note, same numbering as order (unchanged)
```

Tickets: sk-xr6.86

## Evidence

- **Before:** stop → stop done → resume and stop → resume → stop done printed identical JSON (stop `order` 2, resume `order` 4).
- **After:** the resume created after the stop finished has `created_order` 3 > 2; the one created before has 1 < 2. All 21 instruct tests pass, including the exact-output `status` tests.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.
- Reported by the foreman coordinator from fm-0v5.23.

## Merge Danger

**Door:** two-way

**Blast Radius:** `instruct.py status --json` output

One added field; nothing else changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
