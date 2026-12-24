# Brief: sk-xr6.50

## This build
- Ticket: sk-xr6.50
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.50-file-design-question on fix/sk-xr6.50-file-design-question
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.50-file-design-question
- Base: 07ac1ce87acdef92ee3ef9590092029100a8d27b
- Report: ~/dev/utils/skills/builds/sk-xr6.50/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When a design round passes review, the factory runner files the pictured design question for the owner and only then retires the round. Today runner row 7 runs `retire_design_round` before `start_design_question_writer`, but `closeout.py check_retire` refuses `--design-round` until the design question is open or answered, and the writer worker only drafts the question; nothing files it. The row cannot run as written.


## Read first
- `docket show sk-xr6.50` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/foreman/builds/fm-0v5.10/report.md` (read-only): "Blocking contract gaps" item 1, quoted: "The smallest safe skills change is to start the draft writer first, add a continuation that files the validated pictured question through dispatch, then retire after the filed question is confirmed." and "Do not use `--discard-design-branch`: it skips both proofs."
- `docs/specs/factory-runner.md` rows 6 to 9 and the decisions on design rounds; `factory/factory.yaml` x-runner, the same rows.
- `factory/workers/writer/worker.md` (the design question draft) and the `to-tickets` skill's rules for a `--kind design` question (pinned images, `--design-options`).
- `skills/dispatch/scripts/closeout.py` `check_retire` (the design-round proofs) and `skills/dispatch/closeout.md` step 3.


## Tickets
sk-xr6.50

## Skills
- Use `tdd` at the table seam: `scripts/check_factory.py` and its tests; and at the CLI seam for any new filing script.
- First test red: row 7's effects, in order, leave a filed design question before `retire_design_round`.
- Use `principles` -> `state-machine-skeleton`: the filing is its own row or effect with its own event, not hidden inside retire.
- Use the repo skill `verify-factory-stage-log` before committing.


## Decisions already made
- Order: start the draft writer, file the validated draft through a dispatch script, confirm the question is open, then retire.
- The writer worker keeps drafting only. Filing is a script step the runner calls, which checks the draft (options, pinned image URLs) before `docket question new --kind design`. If an existing script already files a pictured question, reuse it; otherwise add the smallest one.
- `check_retire`'s rule stays: a design round retires only with its question open or answered and its images verified.
- A coordinator's own design round steps in `closeout.md` are unchanged.


## Scope and boundaries
- **Allowed:** rows 6 to 9 in `factory/factory.yaml` and `docs/specs/factory-runner.md`, `scripts/check_factory.py` and its tests, a small filing script under `skills/dispatch/scripts/` with tests, and the writer worker file only to state what its draft must contain.
- **Off limits:** `closeout.py check_retire`, `launch.py`, docket, the foreman checkout (read only).
- **Sibling builds:** sk-xr6.51 edits rows 22 and 31; sk-xr6.52 edits row 11 and `launch.py prepare`; sk-xr6.48 edits rows 34 to 39; sk-xr6.46 edits row 34. Keep table edits to rows 6 to 9.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- `check_factory` passes and a table test shows a filed question precedes retire in row 7's path.
- The report gives foreman the exact before and after rows and the filing script's command and output.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.50 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.50-file-design-question. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
