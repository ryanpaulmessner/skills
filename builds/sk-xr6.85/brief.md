# Brief: sk-xr6.85

## This build
- Ticket: sk-xr6.85
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.85-answerer-fields on feat/sk-xr6.85-answerer-fields
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.85-answerer-fields
- Base: 9f532f24e527a72b6d50d1e93d2c42bb62af9f98
- Report: ~/dev/utils/skills/builds/sk-xr6.85/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The factory runner's answer relay records what was answered and where the answer goes in typed fields, not in free text. Foreman's fm-0v5.8 (in review) works around two gaps, raised by the foreman coordinator on 2026-12-22: it packs `answered:<sha256>` or `owner:<docket question id>:<sha256>` into the `result` receipt's opaque `outcome`, and it writes a `Relay target: {address,cwd,pid,created_ms}` line into the answerer packet's evidence text and reads it back by regex.


## Read first
- `docket show sk-xr6.85` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/loop_record.py`: `RUNNER_FIELDS` (~795), `_check_runner_fields`, the `runner` command.
- `skills/dispatch/scripts/launch.py`: `launch_worker` (~605) and the `worker … --packet` command (~2783); `skills/dispatch/scripts/validate_result.py` (`read_answerer`).
- `docs/specs/factory-runner.md`: decision 23, the answerer worker (~105, ~176, ~249, ~264), row 14.
- Read-only, for how foreman uses them today: `~/dev/utils/foreman` (grep `Relay target`, `answered:`, `RUNNER` / `result`), and `~/dev/utils/foreman/builds/fm-0v5.8/` if present.


## Tickets
sk-xr6.85

## Skills
- Use `tdd` at the CLI seams (`loop_record.py runner …`, and wherever the packet is validated) with the fixtures those tests use.
- First test red: a `result` runner line with `digest` and `question_id` is refused today as an unknown field.


## Decisions already made
- `result` gains optional `digest` (string, 64 lowercase hex: sha256 of the result file's bytes) and `question_id` (string, a docket question id) fields. Both optional, so receipts without them still validate; wrong types or shapes are refused. `outcome` stays a string; the spec says it is a plain outcome word and no longer carries packed values.
- The answerer packet gains a structured `relay_target` object with `address` (string), `cwd` (absolute path), `pid` (positive int) and `created_ms` (positive int). The packet is written by the runner (foreman) and read by the answerer worker; if skills has no packet validator today, define the packet's JSON shape in `docs/specs/factory-runner.md` and add the smallest validator next to `validate_result.py` that foreman can call (for example `validate_result.py answerer-packet <file>`), with tests. Say in the report which you did and why.
- No changes to how relays are sent or recorded (`relay_attempt`, `relay_delivered`).
- In the report, list the exact field names and types for the foreman coordinator.


## Scope and boundaries
- **Allowed:** `loop_record.py` runner fields, `validate_result.py` (or a sibling validator), `launch.py` only if the packet is read there, their tests, `docs/specs/factory-runner.md`.
- **Off limits:** foreman, docket, the factory graph, relay sending.
- **Sibling work:** queued publishes (sk-xr6.26, .82, .74, .83, .84, .65, .78) land on main while you work; sk-xr6.65 changes `instruct.py` and `go-state.py`. Keep your diff to the runner receipt and answerer packet.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`), one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests: a `result` line with valid `digest` and `question_id` validates; a bad digest or a non-string question id is refused; an old `result` line validates; a packet with a complete `relay_target` validates and one missing a field or with a bad type is refused.
- `check_factory`, the stage-log check and mutants pass.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.85 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.85-answerer-fields. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
