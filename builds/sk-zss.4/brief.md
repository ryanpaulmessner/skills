# Brief: sk-zss.4

## This build
- Ticket: sk-zss.4
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-zss.4-prototype-skip-review on feat/sk-zss.4-prototype-skip-review
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-zss.4-prototype-skip-review
- Base: 2ba46a23dd4509f22770ec01a303281c872fe6dd
- Report: ~/dev/utils/skills/builds/sk-zss.4/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A prototyping project's builds skip the review stage, on the factory graph, and leave the gate evidence docket already accepts, so the build's typed merge goes through. A production or personal project's builds still go through review.


## Read first
- `docket show sk-zss.4` and `docket show sk-zss` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/docket/builds/docket-p9m.21/report-r2.md`, "Dispatch contract" (read-only). It is merged and installed. In short: from the project checkout, `docket repo review-routing --json` returns exactly `project_type` (string or null) and `needs_review` (boolean or null). Use only a literal `false` to skip review. It is not a merge verdict. Docket's reader already accepts a passing gate check at the pushed head on `build → publish`; a stage move alone, a failing gate, or the same pass on a personal project all refuse.
- `factory/factory.yaml`: stages, edges and any prototyping path; `skills/dispatch/scripts/launch.py`: `FACTORY_STEPS` and `factory_step`; `loop_record.py`: the stage log and its gate check rows.
- `.claude/skills/verify-factory-stage-log/SKILL.md` and its model files.
- `builds/sk-zss.2/` report, for what the earlier build found.


## Tickets
sk-zss.4

## Skills
- Use `tdd` at the CLI seam with fake docket: `closeout.py publish` for a ticket whose project routing returns `needs_review: false`.
- First test red: that build's stage log goes `build → publish` on the graph with the passing gate check at the pushed head, and never enters `review`. A second test: `needs_review: true` and `null` both go through review as today.
- Use the repo skill `verify-factory-stage-log` and update its model for the new edge; a model that no longer matches the code is a finding to report, not something to bend.
- Use `principles` → `state-machine-skeleton`: the skip is an edge with a guard in the table, not a branch hidden in a procedure.


## Decisions already made
- Routing comes only from `docket repo review-routing --json`; only a literal `false` skips review. Null or an error means review.
- The skip writes the same gate check row at the pushed head that docket's reader already accepts; no docket change.
- Fix rounds and design (visible) paths keep working on the prototyping path: say in the report how each behaves, with a test for a fix round.
- The live form-engine check in the ticket is the owner's, after merge. Do not attempt it; form-engine is parked.


## Scope and boundaries
- **Allowed:** `factory/factory.yaml`, `skills/dispatch/scripts/launch.py` (`FACTORY_STEPS`, `factory_step`), `closeout.py` where publish leaves review, `loop_record.py` stage log if needed, their tests, `scripts/check_factory.py` if the manifest shape changes, the stage-log model under `.claude/skills/verify-factory-stage-log/`, and the matching lines of `skills/dispatch/closeout.md`.
- **Off limits:** the production path's behaviour, docket, the merge guard.
- **Sibling builds** waiting to publish touch the same files: sk-xr6.21 (research edge in `factory.yaml` and the model), sk-xr6.38 (pull pin on the publish row), sk-xr6.39 (runner rows 29-30), sk-xr6.34 and sk-6us (`launch.py`). sk-xr6.42 and sk-xr6.44 are building in `closeout.py approved` and `launch.py` claim sites. Expect a merge round; keep the diff to the skip edge.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests show a prototyping ticket skips review on the graph with accepted gate evidence, and production and unknown routing still review.
- The stage-log model includes the new edge; its check and mutants pass.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-zss.4 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-zss.4-prototype-skip-review. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
