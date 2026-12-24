# sk-zss.1 report

Commit: 35d47902bb26c1905d3441568960b12256f49132 (branch feat/sk-zss.1-merge-types, base 7a2d114). Complete.

## What changed
- `factory/factory.yaml`: `x-house.merge-types` with `protectedPaths` (`agents/claude-hooks/`, `pi/house-guard/`, `factory/`, `.factory/`) and `types` (production, personal, prototyping), each with `owner_approve`, `review`, `gate` (`full` | `builds-and-tests`). New key only, so the merge with sk-v2t's `x-house.models` should be trivial.
- `scripts/check_factory.py`: `_check_merge_types`. When the manifest has `x-house`, the table must exist. It checks:
  - `production` exists with `owner_approve: true`.
  - Every type has bool `owner_approve` and `review`, and a valid `gate`, with no unknown keys.
  - All four default protected paths are listed.
- `loop_record.py`: `HEAD_MOVES` = build→review and review→publish. `record_stage(..., head=)` validates a 40-hex SHA and stores `head` only on those two moves. The CLI gets `stage --head`. Other entries are unchanged, and older entries without `head` still parse.
- `launch.py` `factory_step(head=)`: it tracks the previous stage so each move knows whether it takes the head. Pending/retried entries and printed recovery commands carry `--head`. A head move with no head given logs a warning and is recorded without one. `launch.py round` passes the loop's `Round HEAD`.
- `closeout.py` gates: the publish `factory_step` passes `a.head`.

## Evidence
- TDD tests added: `test_check_factory.py` (table passes; fails on a missing field, bad value, missing production, or any missing protected path), `test_loop_record.py` (head only on the two moves, SHA validation, no-head entries parse), `test_factory_step.py` (head on the right moves, missing-head warning, head kept for retry and printed command), `test_closeout.py` (publish records the branch head on both moves).
- Gates, all passing at 35d4790:
  - `python3 scripts/check.py`: 0 errors.
  - `python3 -m unittest discover -s scripts`: OK.
  - `verify-factory-stage-log` `check.py` (no rule breaks) and `mutants.py` (exit 0).
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 748 OK.
  - Same under `uv run --python 3.9`: 748 OK.
- Recorded with `closeout.py gate sk-zss.1`, with `--gate` for each of these five commands in this order: `python3 scripts/check.py`, `python3 -m unittest discover -s scripts`, `python3 .claude/skills/verify-factory-stage-log/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`. Result: ok.

## Review notes
- Standards: the code follows the existing style. There is no new abstraction beyond one frozenset and a `prev` tracker. The model needed no edit (generated tables only), and its docs are unchanged.
- Spec: this covers decisions 1-4, 6, 9 and 10, as far as this ticket goes. No guard, docket or review-skip change.
- Risk (wire format): `head` is an additive JSON key, and the reader ignores unknown keys. A bad head raises, which goes through the existing unlogged-retry path, so it can't corrupt the log.
- Open points for the coordinator:
  1. The correct→review move (a fix round returning to review) carries no head, per the brief's "only those two moves". `review→publish` still records the final head, so the verdict at head still works. If docket needs "gate at head" after a fix round, sk-zss.2 may want `correct→review` added to `HEAD_MOVES`.
  2. The check requires all four default paths, so a project-wide list can't drop any of them. It is stricter than the brief's `factory/` requirement.
  3. `docs/specs` and `SKILL.md` for dispatch were not touched. Nothing in them describes the stage entry fields.
- Unverified: a live `launch.py round` writing `head`. Only the unit path (`factory_step` with a head) is tested. The `Round HEAD` read in `log_round` is untested directly.
