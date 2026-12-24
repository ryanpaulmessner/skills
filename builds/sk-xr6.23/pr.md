## Summary

Before merging a solo build, the coordinator reruns its gates on the current main whenever main has moved since the build was gated, even when Git would merge cleanly. Builds still publish in parallel; there is no publish order.

```diff
 closeout.md  step 6, Solo builds
-  run approved <ticket>
+  remote base differs from gates.json's base, or either unknown → regate <ticket> first, even on a clean merge
+  base moves again before merge → repeat; then approved <ticket> (or --pull <url>)
 closeout.md  step 6, Base moved while the PR is open
-  PR only behind → leave it alone
+  PR only behind → leave its head unchanged; apply the solo-build gate check before approved
```

Tickets: sk-xr6.23

## Evidence

- **Why:** PR #268 merged cleanly into main at 674cd37, and the combined tree then failed the score test with `KeyError: 'to'`. The build's own gates had passed on its older base. A regate on the moved base catches that before the merge.
- **Guidance test:** five fresh Pi sessions, after the change, given a clean but stale merge: 5/5 ran `regate` before `approved`, also with an unknown base, said to repeat it if the base moved again, and left the PR head unchanged. Before the change, sessions cited the old "a base move alone needs no rerun" rule.
- **Owner decision:** docket question sk-q-d5881c54732cc7b1, "Regate before merge only; keep publishing in parallel". The publish-order replay from round one (`builds/sk-xr6.23/evidence/replay.py`) is background only.
- **Gates:** `scripts/check.py`, and the dispatch and scripts suites on both Pythons, pass at the build head.

Guidance only: no script, docket or approval change.

## Merge Danger

**Door:** two-way

**Blast Radius:** close-out

A solo merge pays one regate run whenever main moved after its gates.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
