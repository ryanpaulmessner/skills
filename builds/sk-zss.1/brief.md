# Brief: sk-zss.1

## This build
- Ticket: sk-zss.1
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/zss1-merge-types on feat/sk-zss.1-merge-types
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): zss1-merge-types
- Base: 7a2d11475e43766dfa286211aa8cd77c36aedb2e
- Report: ~/dev/utils/skills/builds/sk-zss.1/report.md
- Test-session model: anthropic/claude-sonnet-5-5

## Goal
The shared factory defines the merge types (production, personal, prototyping) and the always-protected paths in one table, the factory check validates it, and every build→review and review→publish stage-log move records the head commit it was made at.


## Read first
- `docket show sk-zss.1` and `docket show sk-zss` in the main checkout.
- The approved spec and its design pack. They aren't committed yet, so read them from the main checkout, not your worktree: `~/dev/utils/skills/docs/specs/merge-types.md` (decisions 1-4, 6, 9, 10) and `~/dev/utils/skills/docs/specs/merge-types.design.md` (Data). Don't copy them into your branch.
- `factory/factory.yaml` (`x-house`), `scripts/check_factory.py`, `scripts/check_factory_schema.py`, `scripts/test_check_factory.py`.
- `skills/dispatch/scripts/loop_record.py` (stage log entries, `parse_stage_log`), and where `launch.py`/`closeout.py` call `factory_step` for build→review and review→publish.
- `.claude/skills/verify-factory-stage-log/SKILL.md`.


## Tickets
sk-zss.1

## Skills
- `tdd`. Seams: the factory check passes with the table; it fails when a type lacks `owner_approve`, `review` or `gate`, or when `factory/` isn't in the protected paths. A stage entry for build→review and review→publish carries `head: <sha>`; an older loop record without `head` still parses.
- Run `verify-factory-stage-log` (check and mutants) before committing; the stage-log change is its trigger.


## Decisions already made
- Table and field names as the spec's Data view gives them. Put it under `x-house` in `factory/factory.yaml`.
- Default protected paths: `agents/claude-hooks/`, `pi/house-guard/`, `factory/`, `.factory/`.
- `head` is the full SHA of the build branch at the move. Only those two moves get it; other entries stay as they are.
- No guard, docket or review-skip change (later tickets).


## Scope and boundaries
Allowed: `factory/factory.yaml`, `scripts/check_factory*.py` and their tests, `skills/dispatch/scripts/loop_record.py`, the `factory_step` calls for those two moves in `launch.py`/`closeout.py`, their tests, `.claude/skills/verify-factory-stage-log/` if the model needs the field.

Off limits:
- docket, dotfiles hooks, `docs/specs/merge-types*` (owner's approved text).
- Running siblings: sk-v2t (launch.py fallback, model_fallback.py, factory.yaml `x-house.models`), sk-vk9 (launch.py slot asks, closeout.py retire), sk-xr6.7 (docs only). Expect a merge in `factory.yaml` with sk-v2t; keep to a new key.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, and the verify-factory-stage-log check and mutants pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-zss.1 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/zss1-merge-types. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
