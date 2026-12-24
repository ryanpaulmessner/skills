# Brief: sk-xr6.17

## This build
- Ticket: sk-xr6.17
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-17-end-row on fix/sk-xr6.17-end-row
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-17-end-row
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-xr6.17/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A retired build's stage log ends with exactly one close-out → end row. Retire never writes the extra off-graph start → end row now seen in five docket builds.


## Read first
- `docket show sk-xr6.17` in the main checkout.
- `~/dev/utils/docket/builds/docket-nwi.13/loop.md`: read-only evidence. The last two rows are the pair, in the same second.
- The same pair in docket-to0, docket-nwi.21, docket-p9m.8 and docket-n36.
- `skills/dispatch/scripts/closeout.py` retire: every `factory_step` or `record_stage` call, and `--also`.
- `loop_record.py` `record_stage`: `frm = 'start' if current in (None, 'end')`.
- docket's `.agents/closeout.toml` and `.factory/imports/house.yaml`, to see what differs from skills: work branch, records queue, install step.


## Tickets
sk-xr6.17

## Skills
`diagnosing-bugs` first: reproduce the double row in a test with the path docket's retire takes. Then `tdd`.
- retire writes one close-out → end row.
- Calling the end move again for an ended build doesn't write start → end. Choose between:
  - `record_stage` refuses or skips end → end when the current stage is end and the target is end
  - retire not calling it twice

  Fix the cause you find, and keep the guard if it's cheap.
- tally on a freshly retired fixture reports 0 off-graph.
- `verify-factory-stage-log` check and mutants pass.


## Decisions already made
- Existing loop.md rows stay as written. History isn't rewritten.
- A new build of the same ticket after end still starts from start, as today. Only an end → end move is the bug.


## Scope and boundaries
Allowed: `closeout.py` retire, `loop_record.py` `record_stage`, their tests, and the stage-log model if needed.

Off limits: docket's files (read-only evidence).

Running siblings, expect merges with them:
- sk-zss.3 (loop_record check entries, closeout gates)
- sk-sj4 (launch.py starts, test_closeout fakes)
- sk-0kq.8 (launch.py fallback)
- sk-d0k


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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.17 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-17-end-row. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
