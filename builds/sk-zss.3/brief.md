# Brief: sk-zss.3

## This build
- Ticket: sk-zss.3
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/zss3-check-entries on feat/sk-zss.3-check-entries
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): zss3-check-entries
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-zss.3/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Each gate run and review verdict leaves one stage-log `check` entry naming the exact head it judged. Docket can then tell, for every merge type, whether the gate and review passed at the head being merged. That includes after a clean base merge, after a fix round, on try-it paths and in prototyping.


## Read first
- `docket show sk-zss.3` in the main checkout: the wire shape in Details, and both notes from docket-bzn's build.
- `docs/specs/merge-types.md`.
- `skills/dispatch/scripts/loop_record.py`: stage log, `HEAD_MOVES` from sk-zss.1, events, tally.
- `closeout.py`: `gate`, `publish` (gates, `merge_moved_base`, `write_documents`, `carry_pass`, the `tested` and `documents` receipt fields, merged in PR 241, sk-mar), `regate`.
- `launch.py`: `round`, `round --sent-back`, `review-start`, from PR 243 (sk-xr6.13).

If PRs 241 and 243 haven't merged by the time you start, merge main when they do.


## Tickets
sk-zss.3

## Skills
`tdd`. Seams: each of these writes exactly one `check` entry with `head` (40 hex) and the right `check` and `result`.
- `closeout.py gate`: result pass, or fail on a failing gate.
- publish's own gate run.
- publish's rerun after a base merge that changes the tree.
- `regate`.
- publish carrying a pass across the documents commit and a clean base merge. The entry is for the pushed head, with `tested` set to the gated head. Leave `tested` out when they're equal.
- the review verdict where it's reached:
  - pass at publish, or at the try-it move when try-it comes first
  - findings at `round`
  - sent-back at `round --sent-back`

Also:
- A gate with no head is refused, never written without one.
- Older logs without `check` entries parse. Tally and stage readers ignore `check` entries as stage moves.
- `verify-factory-stage-log` check and mutants still pass.


## Decisions already made
- The wire shape is fixed with docket (Details and the second note):
  - `kind: check`, with `check` set to gate or review
  - `head`
  - `result`: pass or fail for a gate; pass, findings or sent-back for a review
  - `stage`, `foreman` and `evidence`
  - `tested`, on gate checks only and only when it differs from `head`

  Don't rename keys. Docket's reader is being built against them.
- One entry per run, appended. For a head, the latest entry wins, and readers do the picking.
- The carry is allowed only under sk-mar's rule: after a clean base merge, the trees differ only in the documents commit's exact paths. Otherwise publish reruns the gates and writes a check without `tested`.


## Scope and boundaries
Allowed: `loop_record.py` (the `check` kind, its writer and its parsing), `closeout.py` (the gate, publish and regate writers), `launch.py` (the review check at round and at try-it), their tests, the stage-log model if it reads entry kinds, and one line in `closeout.md`.

Off limits:
- docket and its reader
- `HEAD_MOVES` stage-move heads (sk-zss.1)
- the merge-approval rules

Running siblings, expect merges with them:
- sk-czw (closeout.py approved, tip-merge: its gate rerun should also write a check; coordinate by adding the writer to the shared gate path, not tip-merge itself)
- sk-xr6.14 and sk-xr6.16 (factory and `launch.py worker`)
- sk-0kq.8 (launch.py resume and fallback)


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-zss.3 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/zss3-check-entries. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
