# Brief: sk-xr6.54

## This build
- Ticket: sk-xr6.54
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.54-approved-attempt-marker on fix/sk-xr6.54-approved-attempt-marker
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.54-approved-marker
- Base: 350008900524e0ac9defdf083e8e1f14ac1a08a9
- Report: ~/dev/utils/skills/builds/sk-xr6.54/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
If the factory runner dies while it is running `closeout.py approved`, it can tell afterwards that the approval step had started. Today a crash during `approved`, before the integrate row is written, cannot be told apart from an approval never attempted. Foreman's fm-0v5.9 report says not to deploy the runner assuming this window is covered.


## Read first
- `docket show sk-xr6.54` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/foreman/builds/fm-0v5.9/report.md` (read-only): "Unavailable effects, guards and remaining work", the last item, "approved before its receipt".
- `skills/dispatch/scripts/closeout.py`: `approved`, `require_approval`, and where the `merge-approval -> integrate` row and the typed-verdict receipt are written. Note sk-xr6.42 (merged) made `approved --pull` take the same path for a recorded build.
- `skills/dispatch/scripts/closeout.py` `lock_build_tickets`, and sk-xr6.40's interrupted-gate marker if it has merged: the same pattern of a marker written before the step and cleared by the caller.
- `.claude/skills/verify-merge-approval/SKILL.md`: the pinned approval contract.
- `docs/specs/factory-runner.md`: row 27 and the rows from `merging`.


## Tickets
sk-xr6.54

## Skills
- Use `tdd` at the CLI seam with real git and fake `gh` and docket.
- First test red: kill `approved` after the marker is written and before the integrate row; the marker names the pull and head; the next `approved` reports the interrupted attempt and prints no merge.
- Use the repo skills `verify-merge-approval` and `verify-factory-stage-log` before committing.
- Use `principles` for where the marker lives; prefer the existing loop record over a new store.


## Decisions already made
- The marker is durable, tied to the pull request URL and head SHA, written before the first call that may act, and cleared or superseded by the integrate row.
- An attempt with no receipt means stop and report, the same rule as an interrupted gate. Say in the report how a coordinator clears it after inspecting.
- `require_approval`, the merge guard and what `approved` prints on success do not change.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/closeout.py` (`approved` and its direct helpers), `loop_record.py` only if the marker is a loop line, their tests, the rows of `docs/specs/factory-runner.md` and `factory/factory.yaml` x-runner that run `approved`, and the matching lines of `skills/dispatch/closeout.md` step 6.
- **Off limits:** `require_approval`, the merge guard hook in dotfiles, docket, `launch.py`.
- **Sibling builds** waiting to publish touch `closeout.py`: sk-xr6.40 (gate supervisor and the per-ticket lock file), sk-xr6.38, sk-xr6.35, sk-xr6.27, sk-77o. sk-xr6.46 may be building in `retire`. Keep your diff inside `approved`.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests show an interrupted `approved` leaves a marker naming the pull and head, the next run reports it and prints no merge, and an uninterrupted run leaves no stale marker.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `python3 .claude/skills/verify-merge-approval/mutants.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.54 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.54-approved-attempt-marker. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
