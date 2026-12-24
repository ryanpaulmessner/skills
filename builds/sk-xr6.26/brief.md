# Brief: sk-xr6.26

## This build
- Ticket: sk-xr6.26
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.26-research-sendback on fix/sk-xr6.26-research-sendback
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.26-research-sendback
- Base: 9253a3e29fa6e1517d373de0fb3f004e0749d3e3
- Report: ~/dev/utils/skills/builds/sk-xr6.26/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A research build that the owner sends back after its resources were cleaned up stays on the factory graph when it is prepared again. Today `closeout.md` → Research results → Send back says to "prepare a fresh build" once the worktree is gone; `launch.py prepare` then starts from the `review` stage the log kept (after `retire --review`), and neither `factory/factory.yaml` nor the stage-log model has that step, so it is logged `off-graph`.


## Read first
- `docket show sk-xr6.26` in the main checkout.
- `AGENTS.md` in the worktree.
- `factory/factory.yaml`: the research stages and edges, including what sk-xr6.21 (merged today as PR 330, 9253a3e) added (`research_accepted`, `research_ticket`, `retire_research`).
- `skills/dispatch/scripts/launch.py`: `FACTORY_STEPS`, `factory_step`, `prepare`/`go` for a ticket whose loop already exists.
- `skills/dispatch/scripts/closeout.py`: `check_retire` with `--review`, and how sk-xr6.21 handles a research build already cleaned up.
- `.claude/skills/verify-factory-stage-log/` (the `verify-factory-stage-log` skill): the TLA model, `check.py`, `mutants.py`.
- `skills/dispatch/closeout.md` → Research results.


## Tickets
sk-xr6.26

## Skills
- Use `tdd` at the CLI seam with the fakes `test_closeout.py`/`test_launch.py` use; use the `verify-factory-stage-log` skill before committing changes to the factory, `FACTORY_STEPS` or the stage log.
- First test red: a research build retired with `--review`, sent back, prepared fresh with `launch.py go` and rebuilt: some step in its stage log is `off-graph`.


## Decisions already made
- Add the edge the graph lacks (the ticket suggests `review → prepare` or `review → build`, guarded to research tickets sent back after cleanup); pick the smaller one that fits sk-xr6.21's research condition, and say why in the report.
- The code-build send-back path is unchanged.
- The model and its mutants cover the new edge: a mutant that removes it must be caught.
- Update `closeout.md` → Research results → Send back only where the steps change.


## Scope and boundaries
- **Allowed:** `factory/factory.yaml`, `launch.py` and `closeout.py` research send-back handling, their tests, the verify-factory-stage-log model and mutants, `closeout.md` Research results.
- **Off limits:** docket, the code-build send-back path, slot handling.
- **Sibling work:** sk-xr6.82 (gate runner in `closeout.py`) is building; queued publishes (sk-xr6.76, .77, .35, .29, .75, .80, .81, .78) land on main while you work, and sk-xr6.35 also touches `check_retire` (spec epics). Keep your diff to research send-back.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`), one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The CLI test above passes with every stage-log step allowed; the model check and mutants pass, including a mutant for the new edge.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.26 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.26-research-sendback. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
