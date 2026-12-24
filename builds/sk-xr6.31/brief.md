# Brief: sk-xr6.31

## This build
- Ticket: sk-xr6.31
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-31-restart-moved on fix/sk-xr6.31-restart-moved
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-31-restart-moved
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-xr6.31/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Restart a build whose terminal died mid-work using one documented command, and keep its work. Today `go`, `restart`, `resume` and `round` all refuse it.


## Read first
- `docket show sk-xr6.31` in the main checkout. Docket's case (docket-p9m.14) is there.
- `launch.py`:
  - `restart`, and its base and dirty checks
  - `resume`
  - `round`
  - sk-sj4's grant reading: `read_capacity`, `slot_ask`, and the `granted` job match
- `skills/dispatch/recovery.md`.
- `docket slot --help` and `docket slot ask --help`.


## Tickets
sk-xr6.31

## Skills
`tdd` at the CLI, with real git and a fake docket and Herdr:
- A HEAD that descends from the recorded Base SHA restarts, and `loop.md` records the new head.
- A HEAD that diverges from the base is refused.
- A dirty tree gets the documented outcome (see the decision below).
- A grant for the wrong job is refused, and the message names the `docket slot ask <t> <job>` command.

Then `writing-for-agents` for the recovery.md row. Check it with 3 fresh read-only Sol sessions given docket's scenario.


## Decisions already made
- Dirty tree: choose either "refuse, printing the exact stash, restart and stash-pop commands" or "keep it, and name the uncommitted files in the restart brief". Justify the choice in the report. Never discard work.
- Docket's grant jobs don't change.


## Scope and boundaries
- **Allowed:** `launch.py` restart and its grant-mismatch message, `test_launch.py`, `recovery.md`.
- **Off limits:** docket.
- **Running sibling:** sk-77o (t404: `sync-main.py`, `ask.py`, `closeout.py` push).
- **Reviewed, unmerged sibling:** sk-6us changes `launch.py`'s worktree path and adds a `recovery.md` section. Keep your edits apart from both. The coordinator resolves conflicts at publish.
- **Main's broken tests:** main fails two tests until PR 269 (sk-xr6.24) merges. Cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit before recording gates.
- **Running gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal. A tool timeout won't cancel it there.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, and 3/3 drill sessions find the path.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.31 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-31-restart-moved. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
