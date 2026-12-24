# Brief: sk-xr6.15

## This build
- Ticket: sk-xr6.15
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-15-runner-lines on feat/sk-xr6.15-runner-lines
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-15-runner-lines
- Base: 02bea9ac00154fcd680a4c8394c3e8694f264619
- Report: ~/dev/utils/skills/builds/sk-xr6.15/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`loop_record.py runner` appends a `- Runner: {json}` line to a build's `loop.md` under the loop lock, for the three kinds in runner spec decision 23: `watch`, `agent` and `result`. Those lines parse back with their fields, older records still parse, and tally reads them. This is the format the foreman watch ticket consumes.


## Read first
- `docket show sk-xr6.15` in the main checkout.
- `docs/specs/factory-runner.md`: decisions 22, 23 and 29, plus the "agent call" interface list near line 125. Also its pack `docs/specs/factory-runner.design.md` for the data views.
- `skills/dispatch/scripts/loop_record.py`: `stage` and `event` (merged today in PR 243, sk-xr6.13), parsing (`parse_stage_log`), `tally`, and the loop lock.
- `test_loop_record.py`: the existing CLI tests for `event`.


## Tickets
sk-xr6.15

## Skills
`tdd` at the CLI:
- Each kind writes one line under the loop lock and parses back with exactly the decision 23 fields:
  - `watch`: `entry_at`, `from`, `coordinator_to`, `runner_to` (null when no row matches), `agree`, `facts`, `runner_version`, `factory_digest`
  - `agent`: `worker`, `harness`, `model`, `terminal`, `round`, `head`, `inputs`
  - `result`: `worker`, `path`, `outcome`
- A missing required field, or an unknown kind, refuses and writes nothing.
- An older `loop.md` with no Runner lines still parses and tallies as before.
- `tally` reports watch agreement: the count of `agree` true and false, plus the rows where `runner_to` is null, for phase W (decision 29).
- Runner lines never change the stage log's `current_stage`.


## Decisions already made
- The line format is `- Runner: {json}` with a `kind` key and an `at` UTC timestamp, the same shape as `- Stage:` and `- Event:` lines.
- Model it on `loop_record.py event` from sk-xr6.13: same lock, same validation style.
- Paths in `result.path` and `agent.inputs` are written as `~/…` for the home folder, as dispatch now does since sk-cez. sk-cez is in review, so if its helper isn't on main yet, keep paths as given and note it in the report.


## Scope and boundaries
Allowed: `loop_record.py` (the runner subcommand, parsing and tally) and `test_loop_record.py`.

Off limits: `launch.py`, `closeout.py`, the stage-log model (Runner lines aren't stage moves) and the runner itself (foreman).

Running siblings with sent-back merge rounds that touch `loop_record.py`:
- sk-zss.3 (check entries)
- sk-cez (paths)

Expect small merges with both.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.15 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-15-runner-lines. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
