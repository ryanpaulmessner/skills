## Summary

A build that stops and waits for its coordinator is now raised at the next wake even when its ticket has no Go mark. On 2026-12-22 docket-e7x.5's build sat idle for 16 hours after a gate failure because its ticket had no Go, so `go-state.py` never looked at it.

```diff
 go-state.py --grants  needs_attention
   stopped builds from docket stalled (Go queue)            (unchanged)
+  plus: loop.md names a live terminal with ticket=<id>, in this coordinator's scope,
+        native status done|idle → turn_ended, blocked → build_blocked, error → build_error,
+        and no report newer than the current brief
+  skip: issue chats, scratch terminals, working builds, tickets docket stalled already lists
+  unknown status or bad listing for a recorded terminal → exit 1 (unknown); unrelated rows ignored
```

Tickets: sk-xr6.77

## Evidence

- **Before:** a live terminal for a ticket without Go, status `done`, no newer report: `needs_attention` was `[]`.
- **After:** it is listed once with kind `turn_ended` and its terminal; a newer report, an issue chat, a scratch terminal or a working build suppress it; `blocked` and `error` map to their kinds; an odd status on an unrelated terminal changes nothing, the same status on the recorded terminal exits 1. 80 go-state tests and the harness integration test pass.
- **This machine:** the branch's `go-state.py --grants`, run from the main checkout, exited 0 and listed only stopped Go builds (no idle build outside Go existed at the time): `builds/sk-xr6.77/evidence/go-state-live.json`.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** every coordinator's `go-state.py` wake read

go-state now reads `hc ls` and `hc get` when a ticket in scope has a recorded terminal outside the Go queue; a Herdr failure there makes the wake read unknown (exit 1).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
