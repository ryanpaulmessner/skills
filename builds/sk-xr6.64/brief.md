# Brief: sk-xr6.64

## This build
- Ticket: sk-xr6.64
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.64-recovery-states on fix/sk-xr6.64-recovery-states
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.64-recovery-states
- Base: b2dfd46f6263d709dd4821e8eef1d1f0f6f1d40a
- Report: ~/dev/utils/skills/builds/sk-xr6.64/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A recovery agent can tell the factory runner to resume a build that was writing or filing its design question. Today `validate_result.py recovery` rejects `resume_at` values `writing_design_question` and `filing_design_question`: its list of runner states (`RUNNER_STATES`) is written out by hand, and sk-xr6.50 added those two states to the runner table only.


## Read first
- `docket show sk-xr6.64` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/validate_result.py`: `RUNNER_STATES` and `read_recovery`.
- `factory/factory.yaml` x-runner: where states are declared, and `scripts/check_factory.py` for how it reads them.
- `skills/dispatch/scripts/test_validate_result.py`.


## Tickets
sk-xr6.64

## Skills
- Use `tdd` at the CLI seam: `test_validate_result.py`.
- First test red: a recovery resume result naming `filing_design_question` is accepted.


## Decisions already made
- The validator's states must not drift from the runner table again: derive the set from `factory/factory.yaml` at run time if the validator can already read it cheaply, otherwise keep the literal and add a test that fails when the two sets differ. Say which and why.
- A name that is not a runner state is still refused. Verdict and answerer formats are unchanged.


## Scope and boundaries
- **Allowed:** `validate_result.py`, `test_validate_result.py`.
- **Off limits:** the runner table, the worker files, docket.
- **Sibling builds:** sk-xr6.59 edits `read_recovery`'s `owner` outcome in the same file; keep your diff to the state set and its test.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal. If it says the main checkout lock is busy, retry after a minute.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The CLI tests pass for both new states and for the drift check.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.64 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.64-recovery-states. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
