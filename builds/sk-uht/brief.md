# Brief: sk-uht

## This build
- Ticket: sk-uht
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/uht-approval-gates on feat/sk-uht-approval-gates
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): uht-approval-gates
- Base: 94d3a91142c8f7700378eef888db4a35d3029191
- Report: ~/dev/utils/skills/builds/sk-uht/report.md
- Test-session model: anthropic/claude-haiku-5-5

## Goal
The factory check fails unless each kind of owner approval in docket (Go, design question, pull request Approve) maps to exactly one gate in the factory, and dispatch records the gate on each question or step it files.


## Read first
- `docket show sk-uht` in the main checkout.
- `docs/specs/foreman-fork/open-factory-spec.md` decision 14 (the fork's version of this rule) and `docs/specs/factory-runner.md` where it names approval gates.
- `factory/factory.yaml` (stages, gates, `x-house`), `scripts/check_factory.py`, `scripts/test_check_factory.py`.
- Where dispatch files owner asks: `docket question new` and `docket step create` calls in `skills/dispatch/scripts/` and the docs (`SKILL.md` Owner asks, `launch.md` design questions).


## Tickets
sk-uht

## Skills
`tdd`. Seams:
- The check passes on the current factory once the mapping is added.
- Remove the design-question gate, or map Go to two gates: the check fails and names the approval kind.
- A design question filed by `launch.py` records its gate (in the question's evidence or a field docket already accepts; don't change docket).


## Decisions already made
- The mapping is an `x-` key on each gate in `factory/factory.yaml` naming the approval kind it consumes (`go`, `design`, `pull-approve`). Exactly one gate per kind.
- Recording the gate on a question or step uses what docket already stores (for example evidence or a title prefix). If docket has nowhere to put it, report that and record it in the loop record instead.


## Scope and boundaries
Allowed: `factory/factory.yaml` (gate keys only), `scripts/check_factory*.py` and tests, the question/step filing in `skills/dispatch/scripts/` and their tests, the matching doc lines.

Off limits:
- docket, dotfiles.
- Running siblings: sk-zss.1 (factory.yaml `x-house.merge-types`, check_factory.py `_check_merge_types`; reviewed, publishing soon), sk-mar (closeout.py gates), sk-lnd (dispatch refused-question path), sk-a8h (docs). Expect merges in `factory.yaml` and `check_factory.py`; keep to new keys and a new check function.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-uht --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/uht-approval-gates. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
