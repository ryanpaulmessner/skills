# Brief: sk-xr6.28

## This build
- Ticket: sk-xr6.28
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-28-gate-terminal on fix/sk-xr6.28-gate-terminal
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-28-gate-terminal
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-xr6.28/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A build's final gates run once and finish, and no tool timeout cancels them. The builder rules say to run `closeout.py gate` in its own Herdr terminal and wait on that terminal.


## Read first
- `docket show sk-xr6.28` in the main checkout.
- `factory/workers/builder/worker.md`.
- `skills/dispatch/launch.md`'s brief template, where it names the gate commands.
- `hc --skill`, for `hc run` and `hc wait`.


## Tickets
sk-xr6.28

## Skills
Use `writing-for-agents`. Drill: give 3 fresh read-only Sol sessions the builder rules and a brief whose gates take 15 minutes. Count how many plan to run the gate in a separate terminal:
- once before the line is added
- once after the line is added

Save the transcripts under `builds/sk-xr6.28/`. Don't name the expected answer in the drill prompt.


## Decisions already made
- Add one line to the builder rules.
- Don't change the gates themselves or `closeout.py gate`.


## Scope and boundaries
**Allowed:**
- `factory/workers/builder/worker.md`
- `skills/dispatch/launch.md`, only if its template contradicts the new line
- drill evidence

**Off limits:** docket.

**Siblings:**
- sk-xr6.25 (reviewed, not merged) adds one line to `worker.md` around line 12. Keep your line apart from it.
- Running now: sk-yrv, sk-6us, sk-xr6.27 and sk-77o.

**Main's broken tests:** main fails two tests until PR 269 (sk-xr6.24) merges. Cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit before recording gates.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- After the line is added, all 3 drill sessions plan a separate terminal.
- These gates pass, run the way the new line says:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.28 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-28-gate-terminal. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
