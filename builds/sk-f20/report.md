# sk-f20 — Ready

Commit `6c766643ba4190f20645d02d49e42d978384a4ed` on `chore/sk-f20-retire-recommend`. Reviewed `408db5840077fcb735f4d3eabf02a51c5c7def43...HEAD` locally. Only `skills/dispatch/scripts/closeout.py` and `test_closeout.py` changed.

## Standards
Ready. No findings to fix or left open. Uses the existing retire parser, preflight and question argv builder. No workflow changes.

## Spec
Ready. No findings to fix or left open. The brief's primary-ticket fallback supersedes the ticket's older “unchanged” example. Without `--recommend`, no recommendation is invented; docket can still warn about that omission. `SKILL.md` does not list retire flags.

## Risk
Ready. No findings to fix or left open. Level 4: the real retire CLI with fake docket showed `--recommend Two --evidence docs/demo.md --evidence x-2` in order, and `--evidence x-1` on both x-1 and x-2 when omitted. Both flags without a question exited 2 before external calls. Existing question reuse is unchanged and does not update prior records. `docket question new --help` confirms the alias and evidence syntax. Declined to judge live rendering: no real question created per brief.

## Evidence and final gates
Red: missing default evidence, unrecognized explicit flags, then both flags accepted with a step (exit 0). Green: 15 focused keep tests OK, including existing-question reuse.

- `nice -n 19 python3 scripts/check.py` and Python 3.9 equivalent: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 286 tests in 144.321s` — OK.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 286 tests in 128.353s` — OK.
- Python 3.9 discovery in `scripts`: `Ran 5 tests in 0.155s` — OK (fixture output `filed sk-new: Review source`).
- `git diff --check` clean; main `docket check`: `{"valid":true,"errors":[],"legacy_skipped":28}`.

No build work remains. Coordinator owns publication and ticket closure. No terminals started. Pre-existing untracked `.pi/` untouched.
