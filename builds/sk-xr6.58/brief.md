# Brief: sk-xr6.58

## This build
- Ticket: sk-xr6.58
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.58-parked-repo-hold on fix/sk-xr6.58-parked-repo-hold
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.58-parked-repo-hold
- Base: 07ac1ce87acdef92ee3ef9590092029100a8d27b
- Report: ~/dev/utils/skills/builds/sk-xr6.58/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A hold that waits for a repo the owner has parked is not reported as stale while that repo stays parked, and is reported as ready to resume when the repo returns. Today `go-state.py` lists any coordinator hold older than an hour under `stale_holds`, and the stop hook then blocks the coordinator's turn end. Coordinators may not ask for a parked repo's return, so the only move is re-recording the same hold every hour (sk-zss.5 on 2026-12-21, waiting on form-engine).


## Read first
- `docket show sk-xr6.58` and `docket show sk-zss.5` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/go-state.py`: how `stale_holds`, `limit_holds` and `ready_to_resume` are built (the model-limit hold is the closest existing pattern).
- `docket hold --help`: the `--waits-on` targets and `--recheck`. `docket coordinator --json`: entries with `source: parked`, keyed by main checkout path.
- `skills/dispatch/go-queue.md`: Hold, and the stale-hold rule.
- `~/.claude/hooks/stalled-go.py` (read-only).


## Tickets
sk-xr6.58

## Skills
- Use `tdd` at the CLI seam: `test_go_state.py` with the suite's fake docket.
- First test red: a hold that names a parked repo, older than the stale limit, is absent from `stale_holds` while the fake `docket coordinator --json` lists that repo as parked.
- Second: the same hold with the repo no longer parked appears under `ready_to_resume`.


## Decisions already made
- Probe first what docket's hold accepts today. If an existing form can carry "waits on parked repo <path>" without a docket change (for example a `--recheck` command, or a marked reason written by a launcher subcommand as `hold-limit` does), use it and add a `launch.py` or `go-state.py` path that writes and reads it. If it needs a new `--waits-on` target in docket, stop and report the exact docket change needed; do not parse free-text reasons.
- Parked state comes only from `docket coordinator --json`.
- Nothing here asks the owner to unpark anything. Other stale-hold rules are unchanged.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/go-state.py`, a small subcommand in `launch.py` if needed to write the hold, their tests, and the Hold lines of `skills/dispatch/go-queue.md`.
- **Off limits:** docket, the dotfiles hooks, `closeout.py`.
- **Sibling builds** in `go-state.py`: sk-xr6.55 (`unreported`), sk-xr6.48 (instruction kinds, in review). Keep your diff to holds.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests show both states, or the report names the docket change needed.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.58 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.58-parked-repo-hold. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
