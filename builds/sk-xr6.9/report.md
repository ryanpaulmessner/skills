# sk-xr6.9 report: a fix round sent at publish is logged

## Summary
- A fix round sent after publish's gates pass and before the PR is posted now logs `publish → review → correct`, so the stage log shows `correct` while the builder fixes.
- `factory/factory.yaml`: one new edge, `publish → review` (`when: Review findings arrive before the pull request is posted.`). The existing `publish → merge-approval` edge got a `when:` as well, because list entries must carry one.
- `launch.py` FACTORY_STEPS: one row, `('round', 'publish'): ('review', 'correct')`. No change to `prepare_round`, the round branch of `main()`, or any `integrate` row.
- Verify model (`FactoryStageLog.tla`): the `Round` guard no longer treats `publishing` as "already published". The comment says a build "already published" is sent back to build, and `publishing` (gates passed, no PR yet) is not that.
- `known-findings.txt`: Finding B's four lines removed (GONE). One new C-family line added, per the coordinator's option 1, with a comment naming sk-xr6.10.
- Merged `main` (sk-xr6.8, PR 205) into the branch. Conflicts resolved by keeping both sides: both FACTORY_STEPS rows (`publish` and `integrate`); the Round guard combines main's `approved`-at-`integrate` case with my `publishing` change; known-findings starts from main's file, with the B lines and my C line applied.

## Evidence
- Test first: `test_fix_round_after_publish_gates_logs_review_correct` (test_launch.py). Failed before the code change (`build → review`, `review → publish` logged instead). Passes after.
- `check.py` before: exit 1, only known findings. Finding B lines: `NoFaults|OneFault FixRoundTracked|StartTracked … log says publish` (4 lines).
- `check.py` after the change: those 4 GONE; one NEW line from the model, `OneFault | FixRoundTracked | build is fixing | log says build` (Finding C drift, sk-xr6.10). Coordinator chose option 1: added as a known C line, with a note.
- After the merge: `check.py` exit 0, `check: only the known findings`. `mutants.py` exit 0, 0 MISSED.
- Final gates at HEAD `ae5d4c4` (closeout gate: `check_gate sk-xr6.9: ok`, `gates fix/sk-xr6.9-publish-round: ok`):
  1. `python3 .claude/skills/verify-factory-stage-log/check.py`
  2. `python3 scripts/check.py`
  3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` (678 tests OK)
  4. `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` (678 tests OK)
- Not run: `replay.py` against the new path. The verify skill asks for replays of new paths; I did not run it, so the claim that the code logs the new path rests on the unit test.

## Merge Danger
- `factory.yaml` is shared config: `stage_graph` reads it, and `check_factory` validates it. Both pass. The new edge only widens `classify`; nothing else changes.
- The Round guard change is a model change. It makes the model match the code for `publishing`. It is not a code fix to Finding C.
- The C line in known-findings stays open until sk-xr6.10 lands. Until then, check.py passes only because that line is listed.

## Review notes
- Standards: reviewed in this session (no subagents). Matches the existing FACTORY_STEPS comment style. No findings open.
- Spec: sk-xr6.9 "Done when" holds: a fix round at publish logs `correct`; Finding B GONE and removed; the rest unchanged apart from the one coordinator-approved C line.
- Risk: shared config (factory.yaml) checked by `check_factory` and the stage-graph tests; no wire-format, public API, or concurrency change. No Critical or Important findings open.
- Unverified: `replay.py` was not run; the sk-xr6.10 line is a model-level finding, not reproduced on real code.

## Commits
- `0eb1ee7` fix(sk-xr6.9): log a fix round sent at publish as review, correct
- `decebf2` chore(sk-xr6.9): model fix round at publish; Finding B GONE in known-findings
- `4913f8d` chore(sk-xr6.9): known finding C drift (sk-xr6.10)
- `ae5d4c4` Merge branch 'main' into fix/sk-xr6.9-publish-round

## Remaining work
- None in this worktree. sk-xr6.10 must fix Finding C and then remove its line from known-findings.txt.

## Terminals
- No child sessions started; nothing to `hc kill`.
