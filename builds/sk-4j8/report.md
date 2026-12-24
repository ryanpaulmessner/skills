# Report: sk-4j8

## Changed
- `skills/dispatch/scripts/closeout.py`:
  - Added `DEFAULT_GATE_TIMEOUT = 1800` (30 minutes) and `GATE_KILL_GRACE = 2` (seconds), plus `gate_timeout_seconds()`, `format_timeout()`, and `run_gate(command, cwd, timeout)`.
  - `run_gate()` launches each gate with `subprocess.Popen(..., start_new_session=True)` and waits via `proc.communicate(timeout=timeout)`. On `subprocess.TimeoutExpired`, it sends `SIGTERM` to the entire process group (`os.killpg(proc.pid, signal.SIGTERM)`), waits up to `GATE_KILL_GRACE` seconds, escalates to `SIGKILL` (`os.killpg(proc.pid, signal.SIGKILL)`) if the group is still alive, drains output, and re-raises `TimeoutExpired` with captured partial stdout/stderr.
  - Updated `run_gates()` to call `run_gate()` using `getattr(a, 'gate_timeout', DEFAULT_GATE_TIMEOUT)` (so `regate` and `queue` inherit the 30-minute default) and catch `subprocess.TimeoutExpired` alongside `CalledProcessError`. `gates.json` format is unchanged.
  - Updated `gate_log()` to record `exit: timeout after <limit>` when a gate times out (e.g. `exit: timeout after 2s`) and handle `None` stdout/stderr safely.
  - Added `--gate-timeout SECONDS` to `gate` and `publish` subcommands, validating a positive finite number of seconds and refusing invalid values with exit code 2 (`refused: --gate-timeout must be a positive number of seconds`).
- `skills/dispatch/scripts/test_closeout.py`:
  - Added `test_gate_timeout_kills_process_group`, `test_publish_gate_timeout`, `test_gate_timeout_rejects_non_positive`, and `test_gate_timeout_sigkills_stubborn_group`.
- `skills/dispatch/launch.md`:
  - Added one conditional positive-recipe rule under **Fills file → Done when** instructing briefs whose gate takes a shared lock to wrap the command as `flock <lock> timeout <limit> <command>` so the lock is released on expiry, and to add `flock -w <seconds>` when waiters should fail instead of queueing.

## Evidence

### TDD (RED → GREEN)
- **Slice 1 (gate timeout + process group kill + log)**:
  - RED: `python3 -m unittest skills.dispatch.scripts.test_closeout.CloseoutTest.test_gate_timeout_kills_process_group_and_logs -v` failed with `AssertionError: 2 != 1 ... closeout.py: error: unrecognized arguments: --gate-timeout 0.5`.
  - GREEN: Passed in `0.676s` (`Ran 1 test in 0.676s OK`), confirming failure within the limit, spawned `sleep 60` child dead (`ProcessLookupError` on `os.kill(pid, 0)`), no `gates.json`, and `gate-fail-1.log` containing timeout, `0.5`, partial stdout `before`, and the command.
- **Slice 2 (`publish --gate-timeout`, non-positive rejection, `SIGKILL` fallback)**:
  - RED: `python3 -m unittest skills.dispatch.scripts.test_closeout.CloseoutTest.test_publish_gate_timeout_and_invalid_values -v` failed with `closeout.py: error: unrecognized arguments: --gate-timeout 0.5`; subsequent run caught `self.cli(..., code=2)` requiring `refused` in stderr, fixed via `parser.exit(2, f'refused: --gate-timeout {exc}\n')`.
  - GREEN: All 4 focused tests (`test_gate_timeout_kills_process_group`, `test_publish_gate_timeout`, `test_gate_timeout_rejects_non_positive`, `test_gate_timeout_sigkills_stubborn_group`) plus `test_gate_record` passed.

### Scratch probe (`sleep 120` with `--gate-timeout 2`)
Ran `skills/dispatch/scripts/closeout.py gate x-1 --gate-timeout 2 --gate 'sleep 120'` in an isolated temporary repo/worktree:
- Result: `exit=1 elapsed=2.20s`
- Stderr: `failed at gates feat/probe: Command '('sh', '-ec', 'sleep 120')' timed out after 2.0 seconds` + log path `gate-fail-1.log`
- Log header: `exit: timeout after 2s`, `command: sleep 120`
- Process check: `pgrep -af '^sleep 120$'` returned empty (no sleep process left behind).

### Final gates
Passing HEAD: `d02cf5c1f872598d256f49930fd41a69d20555a9` (`fix/sk-4j8-gate-timeout`)

Exact gate command list recorded in `~/dev/utils/skills/builds/sk-4j8/gates.json`:
1. `python3 scripts/check.py` — `68 skills, always-on ~2469/2500 tokens, 0 errors` (exit 0)
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — `Ran 551 tests in 345.866s OK` (exit 0)
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` — exit 0 (verified via `closeout.py gate`)

Recorded with:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-4j8 \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```
Output:
```
check_gate sk-4j8: ok
gates fix/sk-4j8-gate-timeout: ok
```

### Not verified
- Live wording sessions for `skills/dispatch/launch.md` were not run (marked optional in the brief).

## Review findings
Diff reviewed against `90d82c61a0fff528d4dd50212cc240f79a5869f4` across all three axes:
- **Standards**: Ready. No Critical or Important findings. Python 3.9+ stdlib only, no unnecessary comments/suppressions, concise single-rule doc edit in `launch.md`. Declined to judge: unchanged failure-summary formatting in `run_gates`.
- **Spec**: Ready. No Critical or Important findings. All ticket and brief requirements met (30m default, `--gate-timeout` on `gate` and `publish`, unchanged `gates.json`, process-group `SIGTERM`→`SIGKILL`, timeout+limit logged, one lock-timeout rule in `launch.md`). Declined to judge: `--gate-timeout` flag on `regate`/`queue` (not requested; both inherit the 30m default).
- **Risk**: Ready. No Critical or Important findings. Safety fact: `start_new_session=True` isolates the gate process group from `closeout.py` and its parent terminal, `gates.json` schema is unchanged, and existing callers without `--gate-timeout` remain compatible (proven by 551-test suite on Python 3 and Python 3.9 plus scratch probe). Known low risk: healthy suites >30m need `--gate-timeout`.

## Remaining work
None. No child test terminals were started.

## Commit SHA
- `d02cf5c1f872598d256f49930fd41a69d20555a9` — `fix(sk-4j8): enforce gate timeout and process-group kill in closeout.py`
