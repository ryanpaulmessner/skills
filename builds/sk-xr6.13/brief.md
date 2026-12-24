# Brief: sk-xr6.13

## This build
- Ticket: sk-xr6.13
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-13-events on feat/sk-xr6.13-events
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-13-events
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-xr6.13/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Every build record shows its holds, recoveries and model fallbacks, and how long review took. Concretely:
- `loop_record.py event` takes decision 22's hold and recovery fields.
- Review entry is logged when review starts.
- A sent-back round logs review → build.


## Read first
- `docket show sk-xr6.13` in the main checkout.
- `docs/specs/factory-runner.md`: decisions 7, 22 and 29, the Evidence section's gaps 1 and 2, and acceptance 14.
- `skills/dispatch/scripts/loop_record.py`: the stage log, `event`, `factory_step` and tally.
- `launch.py`: `factory_step` calls, `round`, `fallback`, recovery.
- `closeout.py`: where review → publish is logged today.
- `skills/dispatch/models.md`, `recovery.md`, `closeout.md`, `go-queue.md` (Hold).
- `.claude/skills/verify-factory-stage-log/`.


## Tickets
sk-xr6.13

## Skills
`tdd`. Seams:
- `loop_record.py event <ticket> hold --cause <c> --state <s> --fact <f> [--recovery <addr>]` writes one event row that parses back with those fields. `recovery` events take `outcome` (resume, owner or abandon), `resume_at`, `reason` and `evidence`. An unknown cause is refused. Older event rows still parse.
- Review is logged when review starts. The coordinator records it with one command when it begins reviewing, for example `launch.py review-start <ticket>` or a `loop_record.py` subcommand; you pick the name. Review → publish (in publish) then gets its own later timestamp. A build that never logged a review start still publishes: the step is logged lazily, as today.
- `launch.py round <ticket> --sent-back --from <f>` logs review → build. The default round still logs review → correct.
- `launch.py fallback` and the recovery paths log a `fallback` or `recovery` event. Holds that `closeout.py retire --keep --waits-on` sets log a `hold` event.
- `verify-factory-stage-log` check and mutants pass. Add a mutant if the model needs the sent-back edge.


## Decisions already made
- The causes are decision 22's list: missing-rule, timeout, result-unknown, agent-failed, launch-failed, install-failed, usage-limit, rebuild, owner.
- Event rows stay in `loop.md`'s stage log; there's no new file.
- Coordinator docs say when to run the review-start command and when to log hold, recovery and fallback. Keep it to one line each in `closeout.md` (Review) and `models.md` or `recovery.md`.


## Scope and boundaries
Allowed: `loop_record.py`, `launch.py` (round's sent-back form, fallback and recovery event calls, the review-start command), `closeout.py` (only the hold event in retire's `--keep --waits-on` path), their tests, the verify-factory-stage-log model if needed, and the one-line doc additions.

Off limits:
- `factory/factory.yaml` stages and edges: review → build must already be an edge. Check it; if it isn't, stop and report.
- `x-runner` rows (sk-xr6.14), the Runner lines (sk-xr6.15), and the worker files (sk-xr6.16).

Running siblings, expect merges with them:
- sk-mar (closeout.py gates)
- sk-czw (closeout.py approved, tip-merge)
- sk-lnd (dispatch refused-question path)
- sk-uht (factory approval gates, launch.py design pick)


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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.13 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-13-events. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
