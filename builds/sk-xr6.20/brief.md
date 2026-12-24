# Brief: sk-xr6.20

## This build
- Ticket: sk-xr6.20
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-20-design-order on fix/sk-xr6.20-design-order
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-20-design-order
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-xr6.20/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A design round's ticket always has an open design question before its build is removed, so docket never hands it another design slot.


## Read first
- `docket show sk-xr6.20` in the main checkout. The case is docket-xg4.35 at 19:29 on 2026-12-19.
- `skills/dispatch/closeout.md` step 3.
- `skills/dispatch/scripts/closeout.py`: `retire`, the `--design-round` and `--discard-design-branch` checks (around line 1233), and how retire checks image pins on `pr-assets`.
- `skills/dispatch/scripts/ask.py`, plus `to-tickets`' design question: the existing helpers for reading a ticket's open questions.


## Tickets
sk-xr6.20

## Skills
`tdd`, with fake docket and hc:
- `retire --design-round` with no open `--kind design` question on a ticket refuses and removes nothing.
- With an open design question on every ticket, it retires as today.
- With `--discard-design-branch`, it retires without a question, as today.
- An answered design question doesn't count.


## Decisions already made
- Step 3 order becomes: check the mockups, file the pictured design question for each ticket (the pins already exist on `pr-assets`), then run retire.
- Retire's refusal names each ticket that's missing a question, and the command that files one.
- The `design` stage and the real build's `design → build` step are unchanged.


## Scope and boundaries
Allowed: `closeout.py` (retire's design-round check), `test_closeout.py`, `closeout.md` step 3.

Off limits: docket, and `launch.py`.

PRs in review that also change `closeout.py` retire (expect small merges):
- 257 (prepared-only retire)
- 263 (`--review`)
- 252 (end row)


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.20 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-20-design-order. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
