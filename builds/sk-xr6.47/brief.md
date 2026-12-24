# Brief: sk-xr6.47

## This build
- Ticket: sk-xr6.47
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.47-relay-record on feat/sk-xr6.47-relay-record
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.47-relay-record
- Base: 2ba46a23dd4509f22770ec01a303281c872fe6dd
- Report: ~/dev/utils/skills/builds/sk-xr6.47/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After a restart, the factory runner knows whether it already relayed an answer to a build. Today `loop_record.py runner` accepts only `watch`, `agent` and `result` lines, so nothing durable says a relayed answer was sent or delivered, and `hc send` has no idempotency key. A lost send reply must never be read as permission to send again.


## Read first
- `docket show sk-xr6.47` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/foreman/builds/fm-0v5.8/report.md`: "What blocks the build" item 3 and "Contracts checked" (read-only).
- `skills/dispatch/scripts/loop_record.py`: the `runner` command and its exact-field checks, and its tests.
- `docs/specs/factory-runner.md`: decision 23 (runner lines) and the rows that relay an answer to a build.


## Tickets
sk-xr6.47

## Skills
- Use `tdd` at the CLI seam: `loop_record.py runner <ticket> <kind> <json>`.
- First test red: the new line kind (or kinds) is accepted with its exact fields and rejected with an extra field; the existing three kinds are unchanged.
- A second test reads a loop with a relay attempt and no delivery and shows it reads as ambiguous, not as unsent.


## Decisions already made
- Record the relay as appended runner lines: one for the attempt, written before `hc send`, and one for confirmed delivery, written after. An attempt without a delivery means stop and hold on restart, never resend. If you find a simpler shape that gives the same guarantee, say why in the report before building it.
- No new factory stage.
- `hc send` itself is not changed.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/loop_record.py` (the `runner` command), its tests, and decision 23 plus the relay rows in `docs/specs/factory-runner.md`.
- **Off limits:** the fields of `watch`, `agent` and `result`; `launch.py`; `closeout.py`; the foreman checkout (read only).
- **Sibling builds:** sk-xr6.38 (waiting to publish) also edits `loop_record.py`, in `record_stage`; keep your diff inside the runner lines. sk-xr6.45 may edit the same spec file for the answerer result.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests show the new line kinds are accepted with exact fields, and an attempt without delivery reads as ambiguous.
- The report gives the exact line formats with an example of each, for foreman.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.47 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.47-relay-record. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
