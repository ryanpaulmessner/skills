# Brief: sk-xr6.72

## This build
- Ticket: sk-xr6.72
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.72-gate-reaper on fix/sk-xr6.72-gate-reaper
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.72-gate-reaper
- Base: 93499b8d1dd441b7418e9c75b37b964848dd0b43
- Report: ~/dev/utils/skills/builds/sk-xr6.72/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The gate supervisor (`closeout.py _supervise_gate`) reaps the orphaned descendants it adopts while the gate runs, and on timeout or cancel it kills and reaps every adopted descendant, not only the gate's process group. On 2026-12-21 five concurrent gates left about 14,000 `git <defunct>` zombies (2,500–2,850 per supervisor) and hit the cgroup pids limit, so other gates failed with EAGAIN. Separately, a timed-out gate left four `git-receive-pack` processes alive: they ran in their own session, outside the group the supervisor kills.


## Read first
- `docket show sk-xr6.72` in the main checkout, including both notes.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `gate_group`, `gate_running` (line ~92: reaps only `-gate.pid` and only after the gate exits), `supervise_gate` (line ~104: `PR_SET_CHILD_SUBREAPER`, the poll loop, `gate_step` effects `forward` and `kill`), `run_gate`, and `GATE_TRANSITIONS`.
- Gate-supervisor tests in `test_closeout.py`: `test_gate_timeout_kills_process_group`, `test_gate_timeout_sigkills_stubborn_group`, `test_gate_reports_the_previous_supervisor_after_caller_sigkill`, `test_publish_refuses_while_gate_supervisor_holds_lock`.
- sk-xr6.40 (PR 301) for why the supervisor is a subreaper.


## Tickets
sk-xr6.72

## Skills
- Use `tdd` at the supervisor seam: run `closeout.py _supervise_gate` (or `run_gate`) on a real `sh` command in `test_closeout.py`.
- First test red: a gate that orphans a few hundred short-lived children and keeps running. While it runs, count the supervisor's zombie children from `/proc` (state `Z`, ppid = supervisor): today they grow with the orphan count. Wanted: at most a handful, and none afterwards. Linux only; skip elsewhere, as the subreaper is Linux only.
- Second test red: a gate whose child starts its own session (`setsid`) and sleeps past the timeout or cancel. Today it survives the group kill. Wanted: gone after the supervisor exits.
- Use `diagnosing-bugs` if a test does not go red the way described here, rather than bending the test.


## Decisions already made
- Reap adopted children continuously in the poll loop (`os.waitpid(-1, os.WNOHANG)` or equivalent). Never reap the gate process itself before `Popen` reads its exit status: either reap only pids other than `gate.pid`, or record the gate's status yourself and keep `gate.returncode` correct. The supervisor's exit code must stay the gate's.
- On `kill` and at the end of cancellation, also signal every remaining descendant the supervisor has adopted or that is still in its subtree (for example, walk `/proc/*/stat` for descendants of the supervisor), then reap them before returning.
- Cancellation, the grace period, the forward-then-kill order and the lock-file marker are unchanged. Existing gate-supervisor tests pass unchanged.
- Non-Linux keeps today's behaviour.
- No change to the factory graph, `launch.py` or docket.


## Scope and boundaries
- **Allowed:** `closeout.py` (the gate supervisor functions only), `test_closeout.py`.
- **Off limits:** docket, `launch.py`, `go-state.py`, `run_tests.py`, and the rest of `closeout.py`.
- **Sibling work** in `closeout.py`: open PRs 319 (sk-6us, retire worktrees), 320 (sk-zss.6, publish review), 323 (sk-xr6.35, `--spec-epic` retire), and sk-xr6.71 (design-round retire); sk-xr6.73 may run beside you in other files. None of them touch the gate supervisor. Keep your diff there.
- **Load:** the full suites start many processes. Run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) and wait on that terminal; run focused tests with `nice -n 19`. Do not run more than one full suite at a time.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The two new supervisor tests above go red first, then pass; the existing gate-supervisor tests pass unchanged.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- The report gives the zombie count the first test measured before and after the fix.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.72 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.72-gate-reaper. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
