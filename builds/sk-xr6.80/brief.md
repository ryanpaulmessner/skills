# Brief: sk-xr6.80

## This build
- Ticket: sk-xr6.80
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.80-instruct-json on feat/sk-xr6.80-instruct-json
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.80-instruct-json
- Base: 39dc0b603908d6f430acaf01ca3c07a1bbfe7df6
- Report: ~/dev/utils/skills/builds/sk-xr6.80/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`instruct.py status <ticket> --json` prints a ticket's owner instructions as JSON, so other tools stop copying `instruct.py`'s `NOTE` regular expression. Foreman's fm-0v5.20 had to copy it (`RepoFacts.instruction_notes/1`) to verify a resume.


## Read first
- `docket show sk-xr6.80` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/instruct.py`: `NOTE`, the instruction dataclass (`kind`, `state`, `order`), `notes`, `binding_stops`, `release_resumed`, `pending`, and the existing `status` subcommand (what it prints today and who calls it: grep the repo and `~/dev/utils/foreman` read-only).
- `skills/dispatch/scripts/test_instruct.py`.


## Tickets
sk-xr6.80

## Skills
- Use `tdd` at the CLI seam with the fake docket the instruct tests use.
- First test red: a ticket with a stop, a prose resume (as docket chat writes them, for example `Owner (2026-12-22, owner-chat): "resume". Lift the hold …`) and an ordinary instruction; `instruct.py status <ticket> --json` prints all three in note order with the fields below.


## Decisions already made
- Output is a JSON array, one object per instruction, in note order: `id`, `kind` (`stop`, `resume`, `ordinary` as the `kind` property computes it), `status` (`recorded`, `seen`, `acting`, `paused`, `done`), `round` and `terminal` (null unless a stop), `order`, and `binding` (stops: whether it binds now, per `binding_stops`; others: null). A ticket without instructions prints `[]`.
- If `status` already prints something for humans, keep that output unchanged without `--json`.
- Read-only: no notes, holds or docket writes.
- Document the command in the module docstring and, in one line, in `skills/dispatch/SKILL.md` → Go queue step 1 if that is where readers look for instruction commands.
- No Foreman changes here.


## Scope and boundaries
- **Allowed:** `instruct.py`, `test_instruct.py`, one line in `SKILL.md`.
- **Off limits:** docket, Foreman, the guards (sk-xr6.79), `go-state.py`.
- **Sibling work:** sk-xr6.76 (already reviewed, queued to publish) changed `instruct.py`'s `outcome` and `release_resumed`; it is not on main yet. Keep your diff out of `outcome`, and expect a small merge at publish.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) and wait on it; one full suite at a time; focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests: the three-instruction case above; `[]` for a ticket without instructions; a stop's `binding` turns false after a later resume is `done`; the human output without `--json` is unchanged.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.80 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.80-instruct-json. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
