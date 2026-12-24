# Brief: sk-xr6.82

## This build
- Ticket: sk-xr6.82
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.82-gate-admission on fix/sk-xr6.82-gate-admission
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.82-gate-admission
- Base: 2773f5126fc098ba9718b2843438ff264ad06a48
- Report: ~/dev/utils/skills/builds/sk-xr6.82/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A gate's execution timeout counts only the time its checks run, not the time spent waiting for a machine-wide gate slot. Today `run_gate` in `closeout.py` (~180–215) starts the timeout at `proc.communicate(timeout=…)`, but docket's gate commands are wrapped by docket's `scripts/gate_slot.py`, which waits for a slot first. On 2026-12-21 a docket gate used its whole 3,300 s queued; on 2026-12-22 a rerun queued for more than 34 minutes. The wrapper's output is captured, so nobody sees the queue position.


## This round
Review finding (Important, Risk): the supervisor's argv changed shape (`_supervise_gate parent command admission_fd locks…`), and each gate starts the supervisor from the file on disk. The coordinator runs `sync-main.py` after every merge while other publishes are mid-run, so a publish that loaded the old `closeout.py` starts the new supervisor with the old argv (`parent command lock…`). The new supervisor takes the first publish lock as the admission fd: it never writes its pid into that lock (the evidence `gate_stalled` reads), hands the lock fd to the gate as `HOUSE_GATE_ADMISSION_FD` (a docket wrapper would write `waiting` into the lock file) and closes it.

- Keep `_supervise_gate parent command lock…` exactly as today (no admission fd) and add a new entry, for example `_supervise_gate_admission parent command admission_fd lock…`, which the new `run_gate` uses. Old callers keep working with a new file.
- Add a test that runs the old argv form against the new script: the lock gets the supervisor pid, no `HOUSE_GATE_ADMISSION_FD` reaches the gate, the gate passes.


## Read first
- `docket show sk-xr6.82` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `run_gate`, `_supervise_gate` (sk-xr6.72's reaping supervisor), `gate_signals`, `gates`, the `gate` and `publish` CLI timeout flags.
- `~/dev/utils/docket/scripts/gate_slot.py` (read-only, docket's): `acquire`, how it reports waiting (`say=print`) and sets `DOCKET_GATE_SLOT`.
- `skills/dispatch/closeout.md` → gates.


## Tickets
sk-xr6.82

## Skills
- Use `tdd` at the CLI seam (`closeout.py gate`) with a fake wrapper script in the test that waits, then signals, then runs a check.
- First test red: a fake wrapper that waits longer than `--gate-timeout` before signalling acquisition, then runs a quick check: the gate passes.


## Decisions already made
- **First, before code: propose the signal.** `gate_slot.py` is docket's, so the acquisition signal needs the docket coordinator's agreement. Send the coordinator (`hc send`) one concrete proposal (for example an environment variable naming a file descriptor or path the wrapper writes `acquired` to, set by `closeout.py`) and wait for the answer, which I will relay after asking docket. Prefer a shape that needs no output parsing and is ignored by commands that don't know it.
- A gate command that never signals runs under today's rule: its timeout starts at launch. Unwrapped gates (this repo's) behave exactly as now.
- Admission wait gets its own limit, separate from `--gate-timeout` (for example `--admission-timeout`, default generous, such as 2 hours); exceeding it fails with a message that says the gate never got a slot.
- Cancellation (SIGTERM, kill, base move) works while queued and leaves no children; the sk-xr6.72 reaping stays intact.
- Waiting lines from the wrapper (queue position) reach the gate terminal live, while the check's own output is still captured as today.


## Scope and boundaries
- **Allowed:** `closeout.py` gate running and its CLI flags, `test_closeout.py`, `closeout.md`.
- **Off limits:** docket (`gate_slot.py` changes are a docket ticket; say what docket must change in your report), `launch.py`, the verify-factory model.
- **Sibling work:** sk-xr6.78 (serial publish mode in `closeout.py`/`go-state.py`) is in its final gates; queued publishes (sk-xr6.76, .77, .35, .29, .75, .80, .81) will land on main while you work. Keep your diff to the gate runner.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`), one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The new test goes red on d5b7baa and green after the change; the existing gate tests still pass.
- These gates pass at the final head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.82 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.82-gate-admission. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
