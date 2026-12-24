## Summary

`loop_record.py tally` now reports the four phase-W measures, so foreman can drop its own copy of the arithmetic. They appear in tally's text output and in its new `--json` output.

```diff
 loop_record.py tally [--json]
   phase 1 flow, off-graph steps, watch agreement     (unchanged)
+  phase_w.followed_builds     attempts watched at every move, select → end
+  phase_w.agreed_streak       agreed followed attempts since the last disagreement (capped at 5)
+  phase_w.bar_met             ≥ 10 followed and a streak of 5
+  phase_w.last5.reviews       entries, missing/repeated entry times, same-second exits, violations  (acceptance 14)
+  phase_w.last5.events        recovery, fallback, hold counts
```

`phase_w` appears only when a record has watch rows. Records without them tally exactly as before. Stage moves are matched by index, so a stale or repeated watch can't count as a followed build or hide a disagreement.

Tickets: sk-xr6.37

## Evidence

Each new CLI test failed before its change and passes now:
- **Followed builds and streak:** ten fully followed builds count, and partial or unwatched ones don't. After a disagreement and one agreement, the streak is 1. A later partial disagreement resets it to 0.
- **Review timing:** 7 entries, with 3 missing or repeated, 1 same-second exit and 4 violations. Older and unwatched builds are left out.
- **Events:** 1 recovery, 1 fallback and 2 holds. A ticket built twice counts only its attempt inside the window.
- **JSON:** an old record's JSON is unchanged, and a watched build adds `phase_w`.
- **Matching:** removing the stage-index check made a stale watch count as one followed build. With it, stale or ambiguous matches can't.

The `test_loop_record` suite runs 64 tests, all passing.

Gates: all four pass at e7d9fc8:
- `scripts/check.py`
- the stage-log check
- the dispatch suite on both Pythons

## Merge Danger

**Door:** two-way

**Blast Radius:** loop tally

The change is read-only reporting. It adds output fields and removes none.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
