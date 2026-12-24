# sk-69t report: launch.py round refuses cleanly

Status: complete. Commit `b38a44b` on `fix/sk-69t-round-clean`. Not pushed.

## What changed

Files: `skills/dispatch/scripts/launch.py`, `skills/dispatch/scripts/test_launch.py`. Round path only.

Choice: rollback, not pre-check. `start()` runs about 100 lines of checks after `prepare_round` has written: docket pickup, stalled state, capacity, approvals, model selection. Moving them all before the write would duplicate that logic and touch the model-selection code that sk-xr6.3 is rewriting. So the round path now restores on refusal:

- `prepare_round` returns the pre-write loop bytes and the brief path.
- `start()` takes an optional `round_guard`. It sets `committed` just before the first side effect: the `send` or the `hc run` launch.
- `main()` round branch: if `start()` raises before `committed`, `restore_round()` writes the original loop bytes back under the loop flock and unlinks `brief-rN.md`. Then it re-raises.
- After `committed`, a refusal is not rolled back. Existing failed-send retry tests depend on that.
- `prepare_round`: if the loop rewrite fails after the brief was written, the brief is unlinked (no orphan brief).

## Evidence

- New tests, written first and red before the fix (loop bytes differed):
  - `test_refused_round_leaves_loop_and_brief_untouched`: `in_review` refusal leaves loop bytes identical, no `brief-r2.md`, no `report-r2.md`, no `hc send`. With `turn_ended`, the same command sends (`t9`), `Fix rounds` goes 0 to 1.
  - `test_refused_round_on_other_pickup_leaves_documents_untouched`: `cannot resume pickup waiting_for_slot` leaves loop bytes and documents untouched.
- Round/resume/restart/fallback subset: 74 tests OK.
- Full suite: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 632 tests OK.
- `scripts/check.py`: 68 skills, 0 errors.
- py3.9: `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: OK.

## Review notes

Ran the review in this session, no subagents. Standards: diff follows the file's existing style. Spec: the three tests in the brief are covered; the ticket's rule, that a refused round leaves loop and brief untouched and the retry succeeds, holds. Risk:

- Persistence: refusal paths no longer leave loop or brief changes. Post-commit behaviour is unchanged.
- Concurrency (open, accepted): `restore_round` writes the original bytes without checking that the loop still matches what this process wrote. It runs after `start()` has released its locks. A concurrent writer in that gap would be overwritten. Ask lock and loop flock make this unlikely; not closed.
- Side effect outside the loop (open, accepted): for agy builds, `install_agy_guard()` runs before the commit point and writes `.agents/hooks.json` plus an info/exclude line in the worktree. Idempotent, not rolled back. Refusals after it leave that file in place.
- Crash mid-restore: a crash between truncate and write leaves a damaged loop. Same exposure as the existing `rewrite()`. Not addressed.

No Critical findings. One Important finding (orphan brief when the loop rewrite fails) was fixed in the same commit.

## Remaining work

None in scope. Open items above are residual risks, not blockers. No discovered work to file; the coordinator decides on the concurrency and worktree-guard notes.

## Gates

Recorded with `closeout.py gate sk-69t` at HEAD `b38a44b85d0f019763bd2770fa5aadf8d94b5b55`: `check_gate sk-69t: ok`, `gates fix/sk-69t-round-clean: ok`.

Commands, in order:
1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

## Try it

Not user-facing: no browser checks, no design change, no preview. Unit-level verification only.

## Test sessions

None started by this build. Nothing to kill.
