# Brief: sk-xr6.27

## This build
- Ticket: sk-xr6.27
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-27-abandoned-records on fix/sk-xr6.27-abandoned-records
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-27-abandoned-records
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-xr6.27/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Relaunching a build never leaves files that make publish fail later. recovery.md says where an abandoned attempt's brief and loop go. When publish's documents step finds an unknown path under `builds/<ticket>/`, its refusal names the file and that rule.


## Read first
- `docket show sk-xr6.27` in the main checkout.
- `skills/dispatch/recovery.md`.
- `closeout.py`'s documents step, which raises "not a document layout path", and the layout paths it accepts.
- `launch.py` restart and resume, and how a relaunch treats the old brief and loop.
- `docket doc path --help`, for the layout paths docket knows.


## Tickets
sk-xr6.27

## Skills
`tdd` at the CLI, with a fake docket and real git:
- An abandoned attempt, recorded the documented way, publishes cleanly.
- An unknown folder under `builds/<t>/` is refused, and the refusal names the file and the recovery.md rule.

Use `writing-for-agents` for the recovery.md line.


## Decisions already made
- Pick between two places and justify the choice in the report:
  - a layout path publish accepts, for example `builds/<t>/attempts/<n>-brief.md`, recorded in loop.md
  - outside `builds/`
- If the choice needs a docket layout change, say so in the report and don't change docket.
- Also do a read-only scan of `~/dev/utils/docket/builds`, `~/dev/dotfiles/builds` and `~/dev/form-engine/builds` for leftovers like this. List them in the report and don't move them.


## Scope and boundaries
- **Allowed:** `skills/dispatch/recovery.md`, `closeout.py`'s documents step and its tests, and `launch.py` relaunch, if the rule belongs there.
- **Off limits:** docket and other repos' files.
- **Running siblings:**
  - sk-6us (t3wk): `launch.py` worktree paths, `closeout.py` retire
  - sk-yrv (t3wb)
  - sk-xr6.25 (t3w1)
  - sk-mk2 (t3x0)

  Expect small conflicts. The coordinator resolves them at publish.
- **Main's broken tests:** main fails two tests until PR 269 (sk-xr6.24) merges. Cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit before you record gates.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- The report includes the leftover scan.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.27 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-27-abandoned-records. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
