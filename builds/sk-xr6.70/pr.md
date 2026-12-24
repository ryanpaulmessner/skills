## Summary

A build the coordinator has reviewed stops blocking the stop hook once the review is saved, whatever round number the file has. On 2026-12-21 the docket coordinator's docket-e8q, reviewed and waiting on a Mac check, stayed in go-state's `unreported` list, and the stop hook blocked every turn until they hand-wrote a `- Reviewed:` line into its loop.md.

```diff
 go-state.py unreported
-  reviewed if builds/<t>/review<N>.md for the report's own round is newer than report<N>.md
+  reviewed if any builds/<t>/review.md or review-r<N>.md is newer than the report
 closeout.md step 2
+  save the review at the path from `docket doc path review <ticket> --next`
```

The round-matched rule (sk-xr6.55) missed this because `docket doc path review --next` numbers reviews by count, not by report round: docket-e8q had `report-r3.md` and its first review would be `review.md`.

## Evidence

Nothing to try by hand; it shows the next time a reviewed build waits on something else.

- **Before:** `python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_newer_review_covers_round_three_even_without_a_round_three_review` failed with `['a-1', 'a-2'] != ['a-2']`: a newer `review.md` left the `report-r3.md` build listed.

  **After:** it passes. An older `review.md` still leaves it listed.

- `python3 skills/dispatch/scripts/test_go_state.py`: 66 tests pass. One sk-xr6.55 test, now `test_only_newer_review_files_cover_the_current_report`, changed only its cross-round expectation; its same-round, older, equal-time and slot-wait cases are unchanged.

## Merge Danger

**Door:** two-way

**Blast Radius:** go-state's unreported list and the stop hook, in every repo

Only which reports count as reviewed changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
