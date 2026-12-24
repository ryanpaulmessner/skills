## Summary

`closeout.py approved` now leaves a mark in the build's `loop.md` before it checks approval, so a run that is killed partway is visible to the next one. Before, a process killed between docket's answer and the stage-log write left no trace: a rerun could not tell a clean first check from a half-finished one. The factory runner needs that distinction to report "result unknown" instead of handing out a merge command.

```diff
 closeout.py approved <ticket>   (and --pull for a recorded build)
+  loop.md:  - Approval attempt: {"pull": "<url>", "head": "<sha>", "status": "started"}
   docket approval lookup
   stage log: merge-approval -> integrate, evidence "<url> at <sha>"
+  an unresolved attempt from an earlier run -> stop, print no merge command
```

- An attempt is resolved only by a later allowed `merge-approval → integrate` row for the same pull and head. An older row for the same pin does not count.
- A normal refusal (not approved yet, stale head) clears its own attempt, so it can be retried as before.
- A successful run prints exactly what it printed before. `require_approval`, the merge guard and pulls with no recorded build are unchanged.
- Recovery is by hand and documented in `closeout.md` step 6: check nothing is still running, inspect the pull, then append a `cleared` line with the exact pin and rerun. The clear line is not approval.
- The runner spec and `factory.yaml` notes map an unresolved attempt to row 35 (`result unknown`).

## Evidence

Nothing to try by hand: it shows only when `approved` is killed mid-run.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_approved_stops_on_an_interrupted_attempt_without_an_integrate_row` failed with `[] != [(pull, head)]` after a real `SIGKILL` before the integrate row.

  **After:** it passes: both entry points refuse and print no merge, and a later matching integrate row resolves the attempt without a duplicate row.

- A second test kills a recheck during the docket lookup and shows the earlier integrate row does not resolve it.
- A returned refusal can be retried; the existing successful-rerun tests leave no stale mark.
- `python3 .claude/skills/verify-merge-approval/check.py` and its `mutants.py` pass; their fixture now supplies a loop file, with no assertion changed.

Not verified: a live GitHub merge, and foreman's consumer of row 35.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every coordinator runs `approved` before each merge. The new way it can stop you is an unresolved attempt: that needs the hand check above, and it never prints a merge command by itself.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
