# Brief: sk-xr6.52

## This build
- Ticket: sk-xr6.52
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.52-after-pick-split on fix/sk-xr6.52-after-pick-split
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.52-after-pick-split
- Base: 07ac1ce87acdef92ee3ef9590092029100a8d27b
- Report: ~/dev/utils/skills/builds/sk-xr6.52/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When the factory runner starts the real build after the owner picks a design, it gets the slot that pick is owed, and the record of the design round's workers survives. Today runner row 11 runs `prepare`, `fill` and `start` as separate steps; `launch.py` takes the ranked `after_pick` grant before preparing only under `go --from`, so in the split path `start` asks for it late and can refuse. And a successful `prepare` rewrites `loop.md` keeping the old stage entries but dropping the old `Runner:` lines, so the design round's agent receipts are lost.


## Read first
- `docket show sk-xr6.52` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/foreman/builds/fm-0v5.10/report.md` (read-only): "Blocking contract gaps" item 3, quoted: "Skills should preserve the receipts and expose ranked after-pick admission to the split path."
- `skills/dispatch/scripts/launch.py`: `prepare_build` (how it rewrites `loop.md` and what it keeps), `go` with `--from` (where the `after_pick` grant is taken), and `start`.
- `skills/dispatch/scripts/loop_record.py`: the `runner` lines (`watch`, `agent`, `result`) and how the stage log is carried across a new build of the same ticket.
- `docs/specs/factory-runner.md` rows 10 to 12; `factory/factory.yaml` x-runner, the same rows.
- `skills/dispatch/launch.md`: "Real build" and "Unretired prototype after a pick".


## Tickets
sk-xr6.52

## Skills
- Use `tdd` at the CLI seam with the suite's fake docket and hc.
- First test red: a loop with a finished design round and `Runner:` lines; after `launch.py prepare` for the real build, those lines are still in `loop.md`, in order.
- Second test red: the split path `prepare`, `fill`, `start` for a ticket with an answered design round takes the `after_pick` grant the way `go --from` does.


## Decisions already made
- `prepare` keeps existing `Runner:` lines when it replaces the build fields, as it already keeps the stage log. No second store.
- The split path gets the same ranked `after_pick` admission as `go --from`. Put it in whichever of `prepare` or `start` makes the two paths share one piece of code; say which and why. If instead row 11 should simply call `go --from` as one effect, show why that is safe for an already-retired worktree before choosing it.
- How a coordinator launches by hand with `go` is unchanged. Docket's slot ranking is unchanged.
- sk-xr6.47 adds two new runner line kinds; preserve every `Runner:` line by prefix, not by a list of known kinds.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/launch.py` (`prepare_build`, and the after-pick slot ask), `test_launch.py`, rows 10 to 12 in `factory/factory.yaml` and `docs/specs/factory-runner.md` only if the row's effects change.
- **Off limits:** `closeout.py`, docket, the foreman checkout (read only).
- **Sibling builds** also touch `launch.py`: sk-xr6.53 (`check_approval` and its call in `start`), sk-xr6.41 (`worker`), and sk-xr6.34 and sk-6us waiting to publish. sk-xr6.50 edits rows 6 to 9. Keep your diff to the two sites named above.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests show `Runner:` lines survive the real build's preparation and the split path takes the `after_pick` grant.
- The report tells foreman what row 11 should now call.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.52 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.52-after-pick-split. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
