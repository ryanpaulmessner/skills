# sk-xr6.8 report: a republish or send-back after approved leaves the stage log at integrate

Status: **complete** for Finding A. All four gates pass at HEAD `68fe9c7f428e53e3f062a83df9b56d59ea6ef804`. Findings B and C remain open and are out of scope.

## Summary

- `integrate` gets an edge to `review` in `factory/factory.yaml`, for a failed merge or a pull request sent back after approval. Its `close-out` edge is now a list entry with a `when`.
- FACTORY_STEPS logs `publish`, `publish visible` and `round` from `integrate` along that edge. A send-back round after approval goes to `correct`, as the model's FixRoundTracked requires.
- `check.py`'s exit contract changed (coordinator decision, question 2): it exits 0 when every finding is KNOWN and none is GONE. NEW, GONE and TLC errors exit 1.
- Finding A is marked fixed in SKILL.md; its lines are removed from `known-findings.txt`.

## Evidence

Commits:

- `5a6e07d` fix(sk-xr6.8): log a republish or send-back after approval from integrate
- `fbfc841` chore(sk-xr6.8): retire stage-log Finding A from known findings
- `68fe9c7` chore(sk-xr6.8): stage-log check exits 0 on the known baseline

TDD: both new tests failed before the change (republish and round after `integrate` logged nothing) and pass after it:

- `test_closeout.FactoryStageTest.test_republish_after_approval_logs_integrate_back_through_review`
- `test_launch.LaunchTest.test_sent_back_round_after_approval_logs_out_of_integrate_to_correct`

Exit contract check, run directly on HEAD:

- Baseline: exit 0, `check: only the known findings`.
- Extra known line (GONE): exit 1.
- Known line removed (NEW): exit 1.

`mutants.py`: exit 0, 8 caught, 0 MISSED.

Gates, recorded with `closeout.py gate sk-xr6.8` at `68fe9c7`. The receipt is `builds/sk-xr6.8/gates.json`, with all four exit 0:

1. `python3 .claude/skills/verify-factory-stage-log/check.py`: exit 0, only the known findings (42 KNOWN, 0 NEW, 0 GONE)
2. `python3 scripts/check.py`: exit 0, `68 skills ... 0 errors`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 679 tests OK
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 679 tests OK

An earlier gate run failed at gate 1 at `fbfc841` (exit 1 under the old contract). That run's log is `builds/sk-xr6.8/gate-fail-1.log`; the passing receipt is the one above.

No browser, preview, or Try-it work: nothing user-facing changed (Visual change: No). This build started no child sessions and no terminals.

## Review notes

**Contract change (say this in the record):** `check.py` exit codes changed. Before: exit 0 only when no rule breaks at all, so the baseline exited 1. Now: exit 0 on the agreed known baseline, exit 1 on any NEW or GONE line or a TLC error. SKILL.md's Run section states it.

**Model deviation:** the brief allowed the `.tla` only when generated tables did not pick up a change. The tables did pick up the edge and rows, but the model's `Round` effect is hand-written. I changed one conjunct: a round from `approved` at `integrate` goes to `fixing`; other cases are unchanged. This is the only hand-written edit to the model.

**Standards:** rows follow the existing FACTORY_STEPS style. The known-findings edit removed only GONE lines. `closeout.py` is untouched.

**Spec:** met. Finding A is GONE. `check.py` ends with only the known findings and now exits 0.

**Risk:**
- Factory graph: one edge, as decided. The validator and `loop_record.stage_graph()` load it.
- Send-back target: after approval, `round` logs `review → correct`, per the model's FixRoundTracked. `merge-approval`'s existing send-back is different; see Remaining work.
- Untested: `publish visible` at `integrate` has no dedicated test (same row shape as the tested `publish` row).
- Untested: a fault during the integrate round (Finding C territory, still open).
- sk-xr6.9 / sk-xr6.10 also touch FACTORY_STEPS. My rows sit in the `publish` and `round` blocks, not in the round launch path that sk-sij is changing.

**Fixed:** none outstanding. No Critical or Important findings were open at the final gate.

## Remaining work

- **merge-approval `review → build`** (coordinator will file): the existing `merge-approval` send-back logs `review → build` while the new `integrate` send-back logs `review → correct`. Both are on-graph. The model's `Round` effect currently matches the code for both. Filing and aligning them is the coordinator's call.
- Findings B and C (sk-xr6.9 / sk-xr6.10).
- SKILL.md is updated for A and the exit contract; if B and C are fixed, their lines go GONE and must be removed in the same change.

## Commit SHAs

- `5a6e07d` fix(sk-xr6.8): log a republish or send-back after approval from integrate
- `fbfc841` chore(sk-xr6.8): retire stage-log Finding A from known findings
- `68fe9c7` chore(sk-xr6.8): stage-log check exits 0 on the known baseline

## Try it

Not user-facing (Visual change: No). No preview, seed, or walkthrough.
