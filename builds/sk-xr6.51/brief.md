# Brief: sk-xr6.51

## This build
- Ticket: sk-xr6.51
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.51-start-writers on fix/sk-xr6.51-start-writers
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.51-start-writers
- Base: 07ac1ce87acdef92ee3ef9590092029100a8d27b
- Report: ~/dev/utils/skills/builds/sk-xr6.51/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After the owner has tried a build, the factory runner starts the worker that writes its pull request. Today runner row 22 (trying to writing_pr on presented) lists only `log_publish`, while row 18, which enters the same state, also starts the writer. After a try-it nothing starts the PR writer and the build waits in `writing_pr` until the timeout row fires.


## Read first
- `docket show sk-xr6.51` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/foreman/builds/fm-0v5.10/report.md` (read-only): "Blocking contract gaps" item 4, quoted: "Add `start_pr_writer` to the skills table row and bump the pin. Row 31's existing `install` adapter starts the close-out writer as part of installation; this change does not extend that precedent to row 22 or change row 31."
- `docs/specs/factory-runner.md` rows 18, 22 and 31; `factory/factory.yaml` x-runner, the same rows.
- `scripts/check_factory.py` and its tests: what it already checks about effects.


## Tickets
sk-xr6.51

## Skills
- Use `tdd` at the table seam: `scripts/check_factory.py` and its tests.
- First test red: every row whose target state is `writing_pr` lists `start_pr_writer`.


## Decisions already made
- Row 22 gains `start_pr_writer`, worded as in row 18.
- Row 31: make the table say what happens. Either list the evidence writer's start as an effect, or state in the row that `install` starts it. Pick the one that matches the spec's other rows and say why. Do not change what `closeout.py install` does.
- If `check_factory` can cheaply check "a row entering a state whose work a worker does starts that worker", add that check; if it needs a new vocabulary, report it instead.


## Scope and boundaries
- **Allowed:** rows 22 and 31 in `factory/factory.yaml` and `docs/specs/factory-runner.md`, `scripts/check_factory.py` and its tests.
- **Off limits:** row 18, the worker files, `skills/dispatch/scripts/`, the foreman checkout (read only).
- **Sibling builds:** sk-xr6.50 edits rows 6 to 9; sk-xr6.52 edits row 11; sk-xr6.48 edits rows 34 to 39; sk-xr6.46 edits row 34. Keep table edits to rows 22 and 31.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- `check_factory` passes and a table test shows every row into `writing_pr` starts the PR writer.
- The report gives foreman the exact before and after of rows 22 and 31.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.51 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.51-start-writers. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
