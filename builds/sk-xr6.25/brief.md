# Brief: sk-xr6.25

## This build
- Ticket: sk-xr6.25
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-25-no-tip-ask on fix/sk-xr6.25-no-tip-ask
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-25-no-tip-ask
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-xr6.25/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A build starts work on its first turn. It never asks whether the base or integration tip has moved: builds can't fetch, and the coordinator says when the base moves.


## Read first
- `docket show sk-xr6.25` in the main checkout.
- `factory/workers/builder/worker.md`.
- `skills/dispatch/launch.md`: how builds start without GitHub credentials (sk-s7s), and what the coordinator sends when main moves.
- `skills/dispatch/closeout.md` Sent back.


## Tickets
sk-xr6.25

## Skills
Use `writing-for-agents`. Drill: give 3 fresh read-only Sol sessions the builder rules plus a sample brief, with these steps:
1. Before you add the line, count how many sessions ask about the tip in their first turn.
2. Add the line.
3. Count again.

Save the drill transcripts under `builds/sk-xr6.25/`. Never name the expected answer in the drill prompt.


## Decisions already made
- One line in the builder rules. It says three things:
  - the base and cached origin refs are current at launch;
  - builds can't fetch;
  - the coordinator sends "tip moved", or a merge round, when the base changes, so don't ask.
- If `launch.md` doesn't already say the coordinator sends that notice, add one line there too.


## Scope and boundaries
- **Allowed:** `factory/workers/builder/worker.md`, `skills/dispatch/launch.md`, and drill evidence.
- **Off limits:** credential isolation, docket.
- **Running siblings:** sk-c5p, sk-xr6.21 and sk-xr6.23 (t3vd). sk-xr6.23 edits `launch.md`'s 'Run in parallel', so keep your edits away from that section.
- Main fails two tests until PR 269 (sk-xr6.24) merges. Cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit before recording gates.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The drill shows the asks drop to zero, and the line is in place.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.25 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-25-no-tip-ask. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
