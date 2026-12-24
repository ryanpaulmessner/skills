# Brief: sk-xr6.59

## This build
- Ticket: sk-xr6.59
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.59-typed-owner-facts on feat/sk-xr6.59-typed-owner-facts
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.59-typed-owner-facts
- Base: 294f39eed2995a17b6c57935484dbd6220c9ece0
- Report: ~/dev/utils/skills/builds/sk-xr6.59/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The factory runner can tell from a record, not free text, that the owner abandoned a build, and can tell which question or step a recovery agent handed to the owner. Today runner row 34 (abandoned) has no trusted fact to fire on, and when a recovery agent's result is `owner`, row 39 cannot tell when that hold has cleared because the result names no question or step.


## Read first
- `docket show sk-xr6.59` in the main checkout.
- `AGENTS.md` in the worktree.
- `builds/sk-xr6.48/report.md` and `builds/sk-xr6.46/report.md` in the main checkout: "Follow-up" and the commands they added.
- `~/dev/utils/foreman/builds/fm-0v5.9/report.md` (read-only): "owner facts and attachment".
- `skills/dispatch/scripts/instruct.py` (`Instruction.kind`, `resume_text`) and `go-state.py` `pending_instructions`.
- `skills/dispatch/scripts/validate_result.py` `read_recovery`, and `factory/workers/recovery/worker.md`.
- `docs/specs/factory-runner.md` rows 34, 38 and 39; `factory/factory.yaml` x-runner.


## Tickets
sk-xr6.59

## Skills
- Use `tdd` at the CLI seams: `go-state.py` output, and `validate_result.py recovery`.
- First test red: `validate_result.py recovery` refuses an `owner` result with no question or step ID and accepts one with a well-formed ID.
- Use the repo skill `verify-factory-stage-log` before committing if any table row changes.


## Decisions already made
- Recovery `owner` result: add one required field naming the docket question or step it filed, checked lexically like the answerer's `question_id`. Update the recovery worker file to say so. Other recovery outcomes unchanged.
- Abandonment: follow the resume pattern only if the owner already has an exact phrase the system gives them. If no such phrase exists, do not invent free-text matching: report what record docket would need (for example an instruction kind) and leave row 34's event as it is.
- Rows 38 and 39 say which reference the runner checks before it treats the hold as cleared.


## Scope and boundaries
- **Allowed:** `validate_result.py`, `factory/workers/recovery/worker.md`, `instruct.py` and `go-state.py` (instruction kinds only), their tests, rows 34, 38 and 39 in `factory/factory.yaml` and `docs/specs/factory-runner.md`.
- **Off limits:** docket, `closeout.py`, `launch.py`, the foreman checkout (read only).
- **Sibling builds:** sk-xr6.55 and sk-xr6.58 edit other parts of `go-state.py`; sk-xr6.50 edits rows 6 to 9; sk-xr6.51 rows 22 and 31.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The CLI tests above pass; the report gives foreman the exact result format and any changed rows, and says plainly what was left for docket.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.59 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.59-typed-owner-facts. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
