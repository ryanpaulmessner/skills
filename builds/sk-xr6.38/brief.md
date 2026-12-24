# Brief: sk-xr6.38

## This build
- Ticket: sk-xr6.38
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/xr6-38-publish-pull-pin on feat/sk-xr6.38-publish-pull-pin
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-38-publish-pull-pin
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-xr6.38/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When `closeout.py publish` succeeds, the loop's publish → merge-approval stage row gains a structured `pull_pin`. Then docket's collision report (docket-p9m.19.7) can join each launch to its PR and the base it was published against.


## Read first
- `docket show sk-xr6.38` in the main checkout. Its notes hold docket's exact field contract:
  - The row keeps `at` and `evidence`.
  - It gains an optional `pull_pin`: `{"pull": <PR URL>, "head": <full head SHA>, "target": <base branch name>, "base": <full base SHA>}`.
  - `pull` and `head` must match the row's existing "URL at SHA" evidence.
  - Pins come from the successful publication itself, never a later head.
  - Older rows without `pull_pin` stay valid.
- `skills/dispatch/scripts/closeout.py` publish: where it merges the base, pushes and writes the publish stage.
- `skills/dispatch/scripts/loop_record.py`: the stage entry format and how rows are written and parsed.
- `.claude/skills/verify-factory-stage-log/`: what it models about stage rows.


## Tickets
sk-xr6.38

## Skills
- Use `tdd` at the publish CLI, with real git and fake gh and docket:
  - After publish, the stage row's `pull_pin` has the PR URL, the pushed head, the target branch and the base SHA that publish merged against. `pull` and `head` equal the evidence.
  - When the base moved and publish re-merged before pushing, `base` is the SHA it finally pushed against.
  - A failed publish writes no `pull_pin`.
  - A loop record from before this change, with no `pull_pin`, still parses and tallies.
- If the row format change touches what the stage-log model checks, use the `verify-factory-stage-log` skill.


## Decisions already made
- Don't add a second pull store; this is one optional object on the existing row.
- Use docket's field names exactly.
- Docket and the pull records don't change.


## Scope and boundaries
- **Allowed:** `closeout.py`, `loop_record.py` and their tests.
- **Sibling work:** these change `closeout.py` and are waiting to publish, so keep your diff narrow and inside publish:
  - sk-c5p (PR 279)
  - sk-zss.2
  - sk-xr6.33
  - sk-xr6.35
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.38 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-38-publish-pull-pin. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
