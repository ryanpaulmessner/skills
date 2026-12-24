# sk-y8q report

## What changed (commit d4edbf5f8616bbe86e0e89932e3931f2af4c148a, only recheck.py + test_recheck.py)
- `MAX_FAILED_PASSES = 3`. `--watch` counts passes where >=1 repo read failed and 0 succeeded (or the `--all` route read failed). Any pass with a good read resets the count. At 3 it prints `recheck: exiting after 3 consecutive failed passes: <last error>` to stderr and returns 1. One-shot exit behaviour unchanged (run_pass now returns ok count and error list too).
- One stderr line per pass: `recheck: pass read N ok, M failed`.
- SIGTERM item: handlers now write to a self-pipe and the wait uses `select` on it, so `--watch` exits at once between passes; a pass in progress finishes first. Deviation from the suggested `threading.Event`: `Event.set()` takes a lock inside a signal handler, which can deadlock if it interrupts the main thread's own `wait()`; a pipe write is signal-safe. Same behaviour. SIGHUP uses the same pipe.
- No dispatch doc line: none describes recheck at a level that needs it.

## Evidence
Tests (via `--watch` CLI with fake docket/hc/go-state): all-failed docket exits 1 after the 3rd pass with error last on stderr; failures with resets never exit; partial pass (one repo ok, one failing, `--all`) keeps running; SIGTERM during a 5s poll wait exits 0 in <1s.
Gates passed at HEAD d4edbf5f8616bbe86e0e89932e3931f2af4c148a, recorded with closeout.py gate:
- `python3 scripts/check.py`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` (598 OK)
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` (598 OK)

## Review
- Standards: follows the file's style; named constant; no new abstractions. Clean.
- Spec: all goal and decision items met, plus SIGTERM item. Clean.
- Risk (concurrency): signal handlers only set flags and write a nonblocking pipe; the pipe is drained after each wait. A SIGTERM mid-pass is honoured after the pass. No persistence/wire-format change.
- Unverified: real systemd behaviour (`Restart=on-failure`, 2s stop timeout); not run here.
- The Carbon WIP stash was reviewed and not used: it counted any error as a failed pass, which contradicts the partial-pass rule. Stash left in place for the coordinator to drop.

No child sessions started. No discovered work.
