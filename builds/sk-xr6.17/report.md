# sk-xr6.17 build report

## What changed

`skills/dispatch/scripts/loop_record.py` now refuses `--to end` if the locked stage log already ends at `end`. `closeout.py retire` needed no change: it already logs one `close-out → end` row. The docket transcript showed a separate manual `loop_record.py stage --to end` command after `retire` for all five affected builds. The recorder mistook that duplicate for a new build from `start`.

Commit: `6cfc9676a230b46128d14d445951e30d49955929` (`fix/sk-xr6.17-end-row`). No remaining implementation work. Do not add a manual end row after a successful retire; reserve the explicit command for a missing row.

## Evidence

- **Red:** the work-branch CLI regression in `skills/dispatch/scripts/test_closeout.py` reproduced `[('close-out', 'end', 'allowed'), ('start', 'end', 'off-graph')]` after `retire` and the separate end command. The first assertion, before the second command, saw just `close-out → end`.
- **Green:** `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.FactoryStageTest.test_replaying_end_after_work_branch_retire_preserves_stage_log` passed. The second command exits 2, leaves `loop.md` byte-for-byte unchanged, and `tally` reports `off-graph steps: 0 in 0 builds`.
- The existing next-build test still starts at `start`. The half-written recovery test passed, and a scratch probe with docket already at `end` but no terminal row appended the missing `select → end` exactly once.
- Model check: 282 NoFaults and 1,402 OneFault states, no rule breaks. `nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py` caught all nine mutants. No model change: an extra manual command after successful retire is outside its modeled actions and covered by the CLI regression.

## Review notes

- **Standards:** Ready. No findings. Validation is at the recorder boundary under the existing lock; the test uses real CLIs and fakes only external systems. No new format or workflow machinery.
- **Spec:** Ready. No findings. Retirement emits one terminal row, replay cannot add another, tally is clean, and a later build still starts from `start`. Existing logs and docket files were read-only evidence.
- **Risk:** Ready. No findings. The lock makes the decision against the persisted log, not cached state or docket's stage alone. The CLI regression proves no write on duplicate; the half-written probe proves docket being at `end` does not suppress a missing row. No live docket retirement or install was run; that would change real records and is outside the fixture-based check.

## Final gates

Recorded in `builds/sk-xr6.17/gates.json` at HEAD `6cfc9676a230b46128d14d445951e30d49955929`, in this order:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

All four exited 0. `closeout.py gate` printed `check_gate sk-xr6.17: ok` and `gates fix/sk-xr6.17-end-row: ok`. `git diff --check` passed and the worktree is clean. Gate terminal `t34g` has exited; no test-agent sessions were started.
