# Brief: sk-xr6.14

## This build
- Ticket: sk-xr6.14
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-14-rows on feat/sk-xr6.14-runner-rows
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-14-rows
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-xr6.14/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`factory/factory.yaml` declares the runner machine under `x-runner`:
- each stage lists the runner states it holds;
- the rows table gives from, event (with source), guard, to and named effects.

The factory check refuses a machine that breaks decision 13's house rules.


## Read first
- `docket show sk-xr6.14` in the main checkout.
- `docs/specs/factory-runner.md`: decisions 12, 13 and 20 (the states table and the 39 rows).
- `docs/specs/factory-runner.design.md`: State, including the TLA model.
- `docs/specs/foreman-fork/`: the fork's decisions 11 and 14, for the shape.
- `factory/factory.yaml`: stages, edges, gates and `x-house.abandon`.
- `scripts/check_factory.py` and its tests.


## Tickets
sk-xr6.14

## Skills
`tdd`. Seams: `check_factory` passes with the rows, and each rule has a failing fixture whose message names the offending state, row, edge or gate.
- A runner state held by no stage, or by two, unless it's an end state.
- `asked` or `held` declared as a stage's own state rather than an interrupt.
- A row that crosses stages with no blueprint edge. The abandon row to `end` is allowed through `x-house.abandon`.
- A blueprint edge with no row.
- The fifth rule, each gate mapping to exactly one approval kind, is already sk-uht's: the `x-approval` key and `_check_approval_kinds`, publishing now. Don't redo it. If sk-uht has merged by the time you start, merge main.


## Decisions already made
- Rows name guards and effects only; their code lives in the runner (decision 12).
- Key names under `x-runner` are yours, within decision 12's shape. Keep rows that share an edge grouped under it if that reads better.
- Copy decision 20's 39 rows faithfully, including the "any but waiting and the end states" rows, expanded or as a declared wildcard.
- Interrupt states (`asked`, `held`) carry `return_to` as data.
- No new stage, gate or edge. If a row needs an edge that doesn't exist, stop and report: that's an ask-first boundary.


## Scope and boundaries
Allowed: `factory/factory.yaml` (`x-runner` only), `scripts/check_factory.py` (or a new `check_runner_rows` module it calls), and their tests.

Off limits:
- stages, edges, gates, workers (sk-xr6.16) and `x-house` keys owned by others
- the dispatch scripts

Running siblings, expect merges in `factory.yaml` and `check_factory.py`:
- sk-uht (approval gates)
- sk-xr6.16 (worker files)
- sk-xr6.13 (stage-log events)


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.14 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-14-rows. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
