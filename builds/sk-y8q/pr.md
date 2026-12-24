## Summary

The recheck watcher shows as failed when it can't read anything, and it stops at once when systemd asks.

```diff
 recheck.py --watch
   each pass:
+    stderr: "recheck: pass read N ok, M failed"
+    every read failed (none ok) → count += 1, else count = 0
+    count == 3 → stderr "exiting after 3 consecutive failed passes: <last error>", exit 1
   wait between passes:
-    time.sleep(poll_step)            # SIGTERM waited up to 5s (PEP 475)
+    select() on a self-pipe the SIGTERM/SIGINT/SIGHUP handlers write to
+                                     # exits at once between passes; a running pass finishes first
```

A one-shot run (without `--watch`) keeps its exit behaviour.

The ticket suggested `threading.Event`. The build used a self-pipe instead: `Event.set()` takes a lock inside the signal handler, which can deadlock, while a pipe write is safe there.

Tickets: sk-y8q

## Evidence

Nothing to try by hand: the dotfiles coordinator will see it in the service's journal.

- **Before:** on 2026-12-18 the dotfiles coordinator found two problems with the service.
  - Every docket call failed (a stale mise shim), yet systemd showed it `active`.
  - `systemctl stop` hit Omarchy's 2s timeout and SIGKILLed it (`status=9/KILL`).

  **After:** the following tests use the `--watch` CLI with a fake docket, `hc` and go-state.
  - A docket that always fails exits 1 after the third pass, with the error last on stderr.
  - A good read between failures resets the count, so the watcher keeps running.
  - A partial pass (one repo OK, one failing, `--all`) keeps running.
  - SIGTERM during a 5s wait exits 0 in under 1s.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9 (598 OK each).
- **Not verified:** the real systemd unit. dot-fhe in dotfiles adds a 30s stop timeout for a pass in progress.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

A watcher that can't read anything now exits, and systemd restarts it with `Restart=on-failure`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
