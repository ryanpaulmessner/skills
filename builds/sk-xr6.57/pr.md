## Summary

Retiring a design round whose startup never confirmed no longer leaves the ticket's next build logged off-graph. Before, `closeout.py retire --design-round --discard-design-branch` on a round still at `prepare` logged nothing, so the ticket's next `launch.py prepare` logged `prepare -> select`, a step the factory has no edge for, and the build was counted off-graph in the tally. The stage-log model found this on 2026-12-21 (finding E).

```diff
 retire --design-round --discard-design-branch     # round still logged at prepare
-(no stage logged)   next prepare logs: prepare -> select   off-graph
+prepare -> end      next prepare logs: start -> select -> prepare
```

- Uses the factory's existing `prepare -> end` edge; no edge added. The ticket stays open.
- A round that reached `design` still waits at `design` after retirement, as before.
- The retire proofs for a design round (open question, verified images) are unchanged.
- Finding E's four lines leave `known-findings.txt`; a new mutant that drops the row reproduces it. Finding D (sk-xr6.56) is untouched.

## Evidence

Nothing to try by hand: dispatch logging.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_preparing_again_after_retiring_an_unconfirmed_design_round_stays_on_graph` failed on `('prepare', 'select', 'off-graph')`. It runs the real `launch.py` and `closeout.py` in a temporary Git repo.

  **After:** passes, with three neighbouring cases: discard retirement at `design`, prepared-only retirement, and launch after a design pick.

- Stage-log check: the four finding-E lines reported `GONE`; after removing them the check lists only finding D and exits 0. All 18 mutants caught.

Not verified: a process killed between archiving the branch and logging the stage; a live Herdr startup failure (the tests use the suite's fakes).

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Applies only to a discarded design round still logged at `prepare`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
