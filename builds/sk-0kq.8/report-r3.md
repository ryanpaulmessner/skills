## What changed

Commit `a14831bb5506c23e52bd92a6a5ddead656d2af5c` on `fix/sk-0kq.8-credit-resume`. After the sk-sj4 merge, `skills/dispatch/scripts/launch.py` now passes a fresh capacity read to the shared `resume` slot helper before switching a live Pi or reopening a stopped one. That helper requires an unexpired `resume` grant for this ticket and verifies capacity after a newly granted reply. No changes to fallback order, restart, or the mark-only agy path. The worktree is clean; nothing was pushed.

## Evidence

- Before: live fallback and stopped-Pi waiting tests reproduced `slot_ask() missing 1 required positional argument: 'capacity'`. With only the caller fixed, the live test reproduced `unreadable docket grants` from its old fixture.
- After: `cd skills/dispatch/scripts && python3 -m unittest -k fallback test_launch` ran 39 tests, all passed. Both waiting paths prove no run, keys or send and an unchanged loop. Wrong-ticket, wrong-job and expired grants likewise produce no terminal action. A stopped-Pi success starts with no grant and reads an explicit `resume` grant after asking; live fallback and limited-model resume also run with explicit grants.

## Review notes

- **Standards:** Ready. Uses sk-sj4's shared check rather than copying grant and expiry policy. Round diff passes `git diff --check`.
- **Spec:** Ready. Keeps the stopped-Pi and live fallback paths behind the same resume grant, without changing restart or the refusal for unrelated errors.
- **Risk:** CLI tests exercise the real checks against fake Docket and Herdr. No live provider or slot allocation was attempted. Gate terminals `t3nq` and `t3p8` exited; no child agents were started.

## Final gate — blocked by sk-xr6.24

All three commands were run in order against `a14831bb5506c23e52bd92a6a5ddead656d2af5c` with `closeout.py gate sk-0kq.8`. The first invocation stopped at gate 2, so gate 3 was run in a second invocation:

1. `python3 scripts/check.py` — passed.
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — exit 1; 863 tests, one failure and one error. `builds/sk-0kq.8/gate-fail-2.log`.
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` — exit 1; 863 tests, the same failure and error. `builds/sk-0kq.8/gate-fail-3.log`.

Both suites reported exactly the two inherited failures named in the brief: `test_model_fallback.ModelFallbackTest.test_house_refuses_factory_without_x_house_models_block` (fixture gets an `x-runner` validation error before the missing-block error) and `test_closeout.FactoryStageTest.test_retire_records_declared_scores_from_the_first_publish` (`KeyError: 'to'` on a non-stage row). Neither was changed. There is no passing gate receipt for this HEAD; rerun the ordered gates after integrating sk-xr6.24.
