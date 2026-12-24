## Summary

A build whose report the coordinator has already acted on is no longer listed as unreported. `go-state.py` listed any in-progress ticket with a current report and no open pull request, so the stop hook kept blocking a coordinator's turn end with "Unreported builds" for work that was already reviewed: a build waiting for a fix-round slot, or one reviewed with a pass but unable to publish behind a conflicting sibling PR. Three coordinators hit this on 2026-12-21.

A report now leaves `unreported` when either is true:

```diff
 go-state.py  ->  unreported
+  dropped: docket capacity (when already read) shows a pending fix_round for the ticket
+  dropped: builds/<ticket>/review[-rN].md is strictly newer than the current report[-rN].md
```

- The review-file rule needs no capacity read, so it also works on the stop hook's path, and it covers a passing review as well as findings.
- Still listed: a report with neither fact, a review for a different round, a review older than or the same age as the report, and a `resume` or untyped slot wait.
- A research send-back and a build that is mid-publish are reported exactly as before.
- No extra `docket capacity` call is made; the existing read is reused.

Left for docket: on the stop hook's path `docket stalled --json` does not say what kind of slot a ticket waits for, so a build with only a pending fix round and no review file can still be listed there. The proposed field (`slot_waits`) is in the build report.

## Evidence

Nothing to try by hand: coordinator tooling output.

- **Before:** `python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_pending_fix_round_is_not_unreported` listed the ticket; the review-file test failed for both `report.md` and `report-r2.md`.

  **After:** `nice -n 19 python3 skills/dispatch/scripts/test_go_state.py` passes 63 tests, including a second capacity call made to fail, a passing review with no slot ask, and the owner's research send-back preserved.

- The first full gate caught a regression (board rows that carry only an ID made the CLI exit 1); fixed, and `test_running_publish_is_not_unreported` passes.

Not verified: the real stop hook in a live coordinator turn under load.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every coordinator's `go-state.py` and stop hook read this list. The failure direction to watch is a report wrongly hidden; a review file must be strictly newer and for the same round to hide one.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
