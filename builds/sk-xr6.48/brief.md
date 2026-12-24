# Brief: sk-xr6.48

## This build
- Ticket: sk-xr6.48
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.48-resume-instruction on feat/sk-xr6.48-resume-instruction
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.48-resume-instruction
- Base: 350008900524e0ac9defdf083e8e1f14ac1a08a9
- Report: ~/dev/utils/skills/builds/sk-xr6.48/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When the owner stops a build and later tells it to resume, the factory runner acts on it: the resume releases the owner's stop and the build continues from where it was held. Any other instruction sent to a stopped build stays pending for a coordinator. Today the runner table has no row for an instruction arriving while a build is held by an owner stop, so nothing would act on it.


## Read first
- `docket show sk-xr6.48` in the main checkout, including its notes.
- `docket question show sk-q-26411cb89cf005d9`: the owner's answer, which settles the behaviour.
- `AGENTS.md` in the worktree.
- `~/dev/utils/foreman/builds/fm-0v5.9/report.md` (read-only): "Script and Docket contracts" and, under "Unavailable effects, guards and remaining work", the item "owner facts and attachment".
- `skills/dispatch/scripts/instruct.py`: `Instruction.kind` (today `stop` when it has an address, otherwise `ordinary`), `stop_reason` (it already tells the owner to say "resume <ticket>"), `binding_stops` and `release_resumed`.
- `skills/dispatch/scripts/go-state.py`: `pending_instructions` and its `{id, ticket, kind}` rows.
- `docs/specs/factory-runner.md` rows 34 to 39 and decisions 22 and 25; `factory/factory.yaml` x-runner, the same rows.


## Tickets
sk-xr6.48

## Skills
- Use `tdd` at two seams: the CLI output of `go-state.py` (a resume instruction is listed with its own kind), and the factory table checked by `scripts/check_factory.py` and its tests.
- First test red: an instruction whose text is the resume the stop reason asks for ("resume <ticket>") is listed with kind `resume`; other free text stays `ordinary`; a stop stays `stop`.
- Use `principles` -> `state-machine-skeleton`: the new behaviour is a row with a guard in the table.
- Use the repo skill `verify-factory-stage-log` before committing.


## Decisions already made
- The owner chose (question sk-q-26411cb89cf005d9): resume is its own instruction type. It releases the owner's stop and the build continues. Any other instruction to a stopped build stays pending for a coordinator; the runner starts no recovery agent for it.
- Recognise a resume by the exact form the stop reason already gives the owner. If telling resume apart needs a change in docket (where instructions are recorded), stop and report it instead of guessing from free text more loosely.
- The typed resume feeds row 39 (owner released) or a new row beside it; say which and why.
- In the same build, from foreman's review: row 36 (owner hold) lists its real effects, a hold event logged and, for a stop, `instruct.py stop`, as decisions 22 and 25 require.
- Also from the report, settle if small, otherwise report as follow-up without building: a typed owner abandonment fact that can drive row 34, and a question or step reference on a recovery-owner result so row 39 can tell its hold has cleared.
- What a stop does, and the coordinator's own handling of instructions in dispatch, do not change.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/instruct.py` and `go-state.py` (instruction kinds only), their tests, rows 34 to 39 in `factory/factory.yaml` and `docs/specs/factory-runner.md`, `scripts/check_factory.py` and its test if the vocabulary is checked, and the lines of `skills/dispatch/SKILL.md` "Go queue" step 1 that name instruction kinds.
- **Off limits:** `launch.py`, `closeout.py`, docket, the foreman checkout (read only).
- **Sibling builds:** sk-xr6.46 edits row 34 and `closeout.py retire`; sk-xr6.47 and sk-xr6.45 may edit other parts of the runner spec. Keep table edits to the rows named above.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- `go-state.py` lists a resume with its own kind, shown by a CLI test; the table has the row for a resume arriving in held after an owner stop; row 36 lists its effects; `check_factory` passes.
- The report gives foreman the exact before and after of each changed row and the new instruction kind.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.48 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.48-resume-instruction. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
