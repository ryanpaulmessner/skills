# Brief: sk-fmh

## This build
- Ticket: sk-fmh
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/fmh-guard-timeout on fix/sk-fmh-guard-timeout
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): fmh-guard-timeout
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-fmh/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When Pi's guard refuses a write because git didn't answer in time, its message says so, instead of the generic "ask the owner" text. The refusal itself is unchanged.


## Read first
- `docket show sk-fmh` in the main checkout.
- `pi/house-guard/check-file.py`: where it catches `ValueError` and prints the owner refusal.
- `~/.claude/hooks/docket-owner.py` (read-only; dotfiles owns it): `QueryFailure` and `GitTimeout`, added by dotfiles' dot-zxb.
- `pi/house-guard/test.ts`: how the existing refusal cases fake docket-owner.


## Tickets
sk-fmh

## Skills
`tdd`, in `pi/house-guard/test.ts`:
- a git query that times out → refused, and the message names git, using docket-owner's own text
- an ordinary owner refusal → the same generic text as today

Write the failing case first.


## Decisions already made
- Print docket-owner's message only for its `QueryFailure`, which includes `GitTimeout`. Every other `ValueError` keeps the generic text.
- The verdict stays refuse.
- If `QueryFailure` can't be imported where `check-file.py` runs, match on the class name instead of adding a dependency. Say which you chose.


## Scope and boundaries
Allowed: `pi/house-guard/check-file.py`, `pi/house-guard/test.ts`.

Off limits: dotfiles' `docket-owner.py` and the other hooks.

Running sibling: sk-fbr (index lock) may touch house-guard's git reads. Expect a small merge.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The two cases above pass.
- Gates:
  - `python3 scripts/check.py`
  - `node pi/house-guard/test.ts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-fmh --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/fmh-guard-timeout. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
