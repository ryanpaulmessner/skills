# Brief: sk-yrv

## This build
- Ticket: sk-yrv
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/yrv-grant-queue on feat/sk-yrv-grant-queue
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): yrv-grant-queue
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-yrv/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Coordinators start exactly what docket grants them. A grant arrives either as a grant notice or from their own `docket capacity --json` read. There are no slot holds, and a lapsed grant is explained. This follows sk-sj4, whose grant-only launcher is merged.


## Read first
- `docket show sk-yrv` in the main checkout.
- The docket repo's `builds/docket-nwi/evidence/tickets-draft.md`, proposal S2 (`~/dev/utils/docket`, read-only).
- `docket capacity --help` and `docket capacity --json`. The `granted` entries carry `ticket`, `job`, `slot`, `at` and `expires`; a grant lapses after 10 minutes.
- `skills/dispatch/go-queue.md`, `launch.md`, `SKILL.md`, `closeout.md` and `models.md`, wherever they mention `remaining`, `next`, slot holds or capacity conditions.
- `skills/dispatch/scripts/go-state.py` and its tests.
- In `launch.py`, sk-sj4's `read_capacity` and `slot_ask`.


## Tickets
sk-yrv

## Skills
- `tdd` on `go-state.py` at its CLI, with a fake docket: it reports `granted` entries, and it doesn't compute slots from `next`/`remaining`.
- `writing-for-agents` for the doc text. The docs name three things: the grant, the 10-minute lapse, and the pause. No text tells a coordinator to file a slot hold or use `remaining`.
- Drop the capacity-condition holds for design rounds; docket now shows those as waiting for a slot.


## Decisions already made
- The stop hooks (`stalled-go.py` and its tests, plus `docket-owner.py`) live in the dotfiles repo under `~/.claude/hooks`. They're outside this build. List any change they need in the report, and the coordinator routes it to dotfiles.
- `pi/house-guard/agy-hook.py`: change it only if it reads slot arithmetic.


## Scope and boundaries
- **Allowed:** the dispatch docs above, `go-state.py` and its tests, `pi/house-guard` if needed.
- **Off limits:** docket and dotfiles.
- **Running siblings:**
  - sk-xr6.21 (t3vb): `closeout.md` Research results
  - sk-xr6.23 (t3vd): `launch.md` 'Run in parallel', `closeout.md` step 6
  - sk-xr6.25 (t3w1): the builder rules, `launch.md`

  Keep away from their sections. The coordinator resolves conflicts at publish.
- Main fails two tests until PR 269 (sk-xr6.24) merges. Before recording gates, cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The checks in the ticket's How to check hold for the files in scope.
- These gates pass:
  - `python3 scripts/check.py`
  - `node pi/house-guard/test.ts`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-yrv --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/yrv-grant-queue. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
