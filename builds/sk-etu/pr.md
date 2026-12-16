## Summary

A parked build whose terminal is gone can start another round in its own worktree and branch. Before, the launcher refused with "already attempted" and there was no sanctioned way on; seven parked docket Mac builds are waiting on this.

```text
launch.py round <ticket>          then fill and start as usual
  refused unless: the build was launched; it is not a design round or a coordinator change;
    its recorded terminal is finished or gone and no live terminal carries any of its ticket labels;
    the worktree exists, is on the recorded branch and is clean; no next-round brief or report exists
  writes brief-rN from the template: same standing rules, a "This round" slot,
    the previous report under Read first, a new report path
  loop record: keeps Base SHA and history; new Brief and Report; Fix rounds + 1;
    Round HEAD; Previous terminal

launch.py start <ticket>          for a round
  worktree HEAD must equal Round HEAD
  queue row must be unclaimed, or "building" with stale_claim true; refused while held,
    stopped, in review, waiting on the owner, or absent from the queue
  the recorded terminal is checked again (a second writer is the risk)
  the design pick is re-checked live; a round can gain an approved pick, never lose one
```

The accepted queue state comes from the real rows for docket-lqi.16, sent by the docket coordinator: a parked build with no terminal reads as `building` with `stale_claim: true`, not as unclaimed.

One fix by the coordinator on top of the build: a round treats the pi harness's untracked `.pi/` folder at the worktree root as runtime state, as close-out already does. Without it every parked pi build would have been refused as dirty.

## Evidence

- **Before:** on a committed, parked build the harness reproduced `already attempted`, and `round` did not exist.
  **After:** `round`, `fill`, `start` launches in the same worktree with `brief-r2.md` and `report-r2.md`; each refusal above leaves the loop record byte-identical; a second round works; publish after a round carries the round's report.
- The coordinator's `.pi/` test failed before its fix and passes after; a `.pi/` folder in a subfolder still refuses.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → OK under the current Python (rerun at publish) and 242 tests OK under 3.9.25 (build's run, before the coordinator's small fix); `scripts/check.py` 0 errors.

**Not verified:** a real round. The docket coordinator runs it for docket-lqi.16 after merge; the report lists the exact commands.

## Merge Danger

**Door:** two-way

**Blast Radius:** launcher

The launcher's ordinary `fill` and `start` now go through the same lifecycle table as a round. Herdr and capacity reads are snapshots: two coordinators starting the same round at the same instant are stopped only by the loop record's lock.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
