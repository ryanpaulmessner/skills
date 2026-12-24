# Brief: sk-xr6.78

## This build
- Ticket: sk-xr6.78
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.78-publish-queue on feat/sk-xr6.78-publish-queue
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.78-publish-queue
- Base: 2773f5126fc098ba9718b2843438ff264ad06a48
- Report: ~/dev/utils/skills/builds/sk-xr6.78/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Tickets waiting for a serial publish stop showing as stalled work or stale holds. Either publishes run in parallel again (if sk-xr6.72's gate supervisor fix made that safe), or `closeout.py publish` gains a recorded serial mode that docket, the stop hook and `go-state.py` account for. Today (2026-12-22) the coordinator chained publishes through `hc wait` terminals and re-recorded hand-made holds every hour.


## Read first
- `docket show sk-xr6.78` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/closeout.md` (publish, gates, base moves), `skills/dispatch/scripts/closeout.py` (`publish`, `gate`, the gate supervisor sk-xr6.72 just changed), `skills/dispatch/go-queue.md` (holds, `stale_holds`, slots), `skills/dispatch/scripts/go-state.py` (`stale_holds`, `publishing`, the publish lock), and `~/.claude/hooks/stalled-go.py` (read-only, dotfiles).
- `docket hold --help`, `docket stalled --help` (installed docket; hold `waits_on`, staleness).


## Tickets
sk-xr6.78

## Skills
- Phase 1 is a measurement, not code. Phase 2 uses `tdd` at the CLI seam with fake docket and Herdr, as `test_closeout.py` and `test_go_state.py` do.


## Decisions already made
- **Phase 1, measure (before writing code):** in your worktree on current main (sk-xr6.72 merged at 2773f51), run the seven gates below as three `closeout.py gate` runs at the same time, each in its own Herdr terminal (`hc run --bg`), without `nice`, as publish runs them. Sample `/proc/loadavg` every 15 seconds from start to the last exit, and count zombie processes (`ps -eo stat | grep -c '^Z'`) at each sample. Record a baseline minute before starting. **If the 1-minute load passes 40, kill your three gate terminals at once** and report what you saw. Then send the coordinator the numbers (baseline, peak and median 1-minute load, peak zombies, wall time, any gate failures), plus your recommendation, with `hc send`, and wait for the answer before Phase 2.
- **Phase 2:** build what the coordinator chooses:
  - **Parallel:** document in `closeout.md` that publishes run in parallel and record the measurement in the report.
  - **Serial mode:** the waiting publish must be recorded so `docket stalled`, the stop hook and `go-state.py` account for it, using existing docket fields (a hold with `waits_on` naming the ticket ahead is the expected shape; a hold with no waits-on goes stale after an hour), and it must start when the one ahead finishes or fails.
- No docket or dotfiles changes in this ticket; if serial mode needs one, say so in your report.


## Scope and boundaries
- **Allowed:** `closeout.py`, `go-state.py`, their tests, `closeout.md`, `go-queue.md`.
- **Off limits:** docket, dotfiles hooks, `launch.py`'s slot handling.
- **Sibling work:** sk-xr6.81 (pr-assets path in `closeout.py`) is building; queued publishes for sk-xr6.21, sk-xr6.76, sk-xr6.77, sk-xr6.35, sk-xr6.29, sk-xr6.75 and sk-xr6.80 will land on main while you work. Keep your diff out of their areas: retire, research, `tip-merge`, worktree sweep, `instruct.py`.
- **Load:** apart from the Phase 1 measurement, run gates through `closeout.py gate` in their own Herdr terminal, one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The Phase 1 numbers are in the report and the coordinator's choice is built.
- Serial mode, if chosen: two publishes queued in series; while waiting, neither ticket appears as stalled in `docket stalled` or in `go-state.py` `stale_holds`, and the second starts when the first ends or fails (CLI tests).
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.78 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.78-publish-queue. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
