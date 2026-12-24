## Summary

`closeout.py publish` no longer writes review stages for a review nobody ran. It used to decide whether to skip review only after the gates passed. If docket's review routing changed from "no review" to "review" in that window, publish logged `build -> review -> publish` and pushed. Reported by foreman's fm-0v5.19 build.

```diff
 closeout.py publish, after gates, before push
-  skip review if routing says needs_review: false; otherwise log review stages as if one ran
+  review recorded for the starting head?  -> publish as before
+  none, and routing literally says false  -> skip review as before
+  none otherwise (review needed, read failed, non-boolean)
+                                          -> exit 1: no review recorded for this head; run review before publishing
+  base moved and gates reran: routing is checked again before push
```

- **Review counts as recorded** when either is in the current round's stage log: a `review` pass, or a coordinator's `review-start` entry at the head.
- **Retries keep working:** the recorded review still counts after close-out's own commits: merges of the base (`chore(<ticket>): merge <base> into <branch>`) and documents commits touching only `tickets/` and the build's records. Any other commit after review needs a fresh `review-start`.
- **Runner spec:** `factory.yaml` and the runner spec gain a `writing_pr` → `reviewing` row for routing that now requires review.
- Builds without a stage log publish as before.

## Evidence

Nothing to try by hand; the change only shows when routing changes during a publish.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_publish_stops_when_routing_changes_during_gates` showed publish exiting 0, logging `build -> review` and `review -> publish`, pushing and opening a PR.

  **After:** the same test sees exit 1 with the refusal, no review stages, no remote branch and no PR.

- More CLI tests with a scratch Git remote cover:
  - routing withdrawn during a base-move rerun;
  - a failed or non-boolean routing read;
  - an ordinary prototyping skip;
  - a recorded pass, and a manual `review-start`;
  - retries across close-out commits;
  - a refused hand commit that reuses the documents subject but changes code.
- Five older publish test setups now call `review-start` before testing reviewed flows.
- `python3 .claude/skills/verify-factory-stage-log/check.py`: no rule breaks in 841 and 3,151 states. `mutants.py`: all 20 mutants caught.

## Merge Danger

**Door:** two-way

**Blast Radius:** every coordinator that publishes through dispatch

Publishing without a recorded review now refuses where it used to succeed. Close-out step 1 already runs `review-start`, so coordinators following it are unaffected. A hand-resolved conflict merge needs the generated subject, or a fresh `review-start`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
