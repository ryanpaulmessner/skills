## What changed

Merged cached main `f35b1cf37bee3e612bdf658172aa348388a1b30d` in merge commit `d67482267824c5c2da6853e194e87a1ea2aa4a87`. No separate fix commit was needed. Worktree clean; nothing pushed.

- **`skills/dispatch/scripts/launch.py` conflict:** kept the shared `resume_session` and routed explicit resume's choice through main's `available_model`, preserving the harness and complex-slice preference. The helper writes the switch notes once; `resume` records one fallback event after confirmation, and its CLI records recovery separately. Stopped fallback still verifies the saved Pi error and requires a resume grant. Both stopped and live startup fallback now run main's startup stage step after a successful continuation; a failed continuation does not advance the stage.
- **`skills/dispatch/models.md` conflict:** kept main's running-build wording and the stopped-Pi bullet.
- **`skills/dispatch/scripts/test_launch.py` auto-merge:** renamed the saved-error fixture that collided with main's similarly named fixture, gave main's startup fallback tests explicit resume grants, and tightened the explicit-resume assertion to require exactly one switch note and event. All 266 branch and 263 main test names are present (273 distinct launcher tests including the new exited-startup case).

## Evidence and review

- **Standards:** Ready. Shared model selection and startup stage handling; no duplicated fallback logging or fixture names. `git diff --check` passed for the merge resolution.
- **Spec:** Ready. Eleven focused CLI tests passed. The new exited-startup regression failed before wiring up the shared stage step (`prepare → build` count 0), then passed with exactly one transition. Both grant waiting tests still pass and send nothing. Startup, resume and fallback cases from both parents ran in the full suites.
- **Risk:** Ready. The tests exercised confirmed and refused continuations and verified the stage/event ordering. No live provider turn was attempted, and no child agents were started. Gate terminal `t48x` exited 0.

## Final gate

`closeout.py gate sk-0kq.8` recorded all three commands in order, exit 0, at HEAD `d67482267824c5c2da6853e194e87a1ea2aa4a87` in `builds/sk-0kq.8/gates.json`:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Final output: `check_gate sk-0kq.8: ok` and `gates fix/sk-0kq.8-credit-resume: ok`. The two upstream test failures from round 3 no longer occur.
