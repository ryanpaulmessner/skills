# Brief: sk-mar

## This build
- Ticket: sk-mar
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/mar-gate-reuse on fix/sk-mar-gate-reuse
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): mar-gate-reuse
- Base: 94d3a91142c8f7700378eef888db4a35d3029191
- Report: ~/dev/utils/skills/builds/sk-mar/report.md
- Test-session model: anthropic/claude-sonnet-5-5

## Goal
`closeout.py publish` only records a passing gate for the exact tree it pushes. When its merge of the base brings in new commits, it reruns the gates at the merged head instead of carrying the builder's pass. A clean merge that breaks tests stops publish.


## Read first
- `docket show sk-mar` and `docket show sk-uzq` in the main checkout (PR 233's case: gates.json `tip` 88831b4, `tested` 196ee6d).
- `skills/dispatch/scripts/closeout.py`: `carry_pass`, `gates` (the `a.receipt` reuse path), the publish merge step, `merge_moved_base` (sk-ujc), `gate_record` and `require_gates`.
- `test_closeout.py`: tests that reuse a `closeout.py gate` receipt (search `receipt`, `tested`, `reuse`).
- `.claude/skills/verify-merge-approval/SKILL.md`: required, since `gate_record`/`require_gates` are its triggers.


## Tickets
sk-mar

## Skills
`tdd`. Seams:
- Builder records a gate pass at H. Main then gains a commit that merges cleanly but makes a gate fail. `publish` reruns the gates at the merge, stops on the failure, and pushes nothing. Today it carries the pass: watch this fail first.
- Already level (the merge brings nothing, so the merged tree equals the tested tree): `publish` still reuses the pass without rerunning.
- `gates.json` after a rerun has no `tested` that differs from `tip`.
Run `verify-merge-approval` (check and mutants) before committing.


## Decisions already made
- Reuse only when the tree to be pushed equals the tested tree (`git rev-parse <head>^{tree}` against the tested commit's tree). Any other merge result means a full rerun.
- Keep `tested` in the record only when reuse happened, and then it must name a commit with the same tree as `tip`. `require_gates` refuses a record whose `tested` tree differs from `tip`'s tree, so old carried records can't pass.
- No change to the Approve rule or the merge guard.


## Scope and boundaries
Allowed: `skills/dispatch/scripts/closeout.py` (gates, carry_pass, require_gates/gate_record as needed), `test_closeout.py`, `skills/dispatch/closeout.md` (the reuse sentence), `.claude/skills/verify-merge-approval/` if its model covers the record.

Off limits:
- docket, dotfiles hooks.
- Running siblings: sk-a8h (docs, maybe go-state.py), sk-zss.1 (closeout.py publish's factory_step head argument; expect a small merge).


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, and verify-merge-approval check and mutants pass.
- Gates:
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `python3 .claude/skills/verify-merge-approval/mutants.py`
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-mar --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/mar-gate-reuse. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
