# Brief: sk-xr6.40

## This build
- Ticket: sk-xr6.40
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/xr6-40-gate-cancel on fix/sk-xr6.40-gate-cancel
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-40-gate-cancel
- Base: e74714941c9915f64af6933a58939f9c992dc14b
- Report: ~/dev/utils/skills/builds/sk-xr6.40/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When something that started a gate is cancelled or times out, the gate stops with it. No gate commands keep running unseen after their caller gave up.

Today `closeout.py` `run_gate` starts each gate with `start_new_session=True`. It kills that group on its own timeout, but an outer caller that kills its own process group doesn't reach the gate. The runner treats an outer timeout as result-unknown and never replays it, so a surviving gate is invisible load, or it writes a receipt or changes a worktree after the fact. This must be settled before the runner drives builds live. Foreman's coordinator found it in their fm-0v5.7 build.


## Read first
- `docket show sk-xr6.40` in the main checkout.
- `skills/dispatch/scripts/closeout.py`: `run_gate` (around lines 57-80) and its callers `gate`, `publish`, `regate` and `tip-merge`. Also how `gates.json` is written.
- `skills/dispatch/closeout.md`: the gates section.


## Tickets
sk-xr6.40

## Skills
- Probe first, in scratch. Start a gate whose command sleeps and spawns a grandchild. Then, from outside, try each of these and record which processes survive:
  - SIGTERM to the caller
  - SIGKILL to the caller
  - SIGTERM to the caller's process group
  - SIGKILL to the caller's process group
- Use `diagnosing-bugs` for the probe and `tdd` for the fix.
- Make cancellation reach the gate group. For example, forward SIGTERM and SIGINT to the gate group, with the same kill grace, and clean up at exit. Use a parent-death signal where Linux has one.
- A SIGKILL of the caller can't be caught. In that case, the next `gate` or `publish` for the same ticket must detect a gate left over from the killed run, through a lock or pid file, and refuse or report it with its pid. It must never write a receipt for it.
- Real-process CLI tests on Linux, cleaning up every process they start.


## Decisions already made
- Gate timeouts and kill grace stay as they are.
- On macOS, where there's no parent-death signal, record the limit in `closeout.md`; don't build for it now.


## Scope and boundaries
- **Allowed:** `closeout.py`, its tests and `closeout.md`.
- **Sibling work** touches `closeout.py`, so keep your diff inside `run_gate` and the gate lock:
  - sk-xr6.35 and sk-xr6.38, waiting to publish
  - sk-xr6.33, PR 285
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.
- Report the probe's before and after table.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The probe's after table shows no surviving gate processes for a caller SIGTERM or group kill.
- A caller SIGKILL is detected by the next gate.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.40 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-40-gate-cancel. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
