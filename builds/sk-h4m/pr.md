## Summary

```text
Publish A reserves x-3 → gates ──────────────────────→ push → remove x-3
Publish B                 list busy → skip → push → PR
Retire                                      append x-1 → x-1 stays queued
```

Publishers try the reservation once. Queue edits take a separate lock so `retire` can append during gates. The carrier removes only its reserved prefix after push.

## Evidence

- **Before:** Two `closeout.py publish` processes in a scratch repo reproduced `failed at documents x-2: closed tickets lock busy after 5s; retry`.
- **After:** `test_concurrent_publish_leaves_reserved_tickets` reached `gh pr create` twice. Only `feat/carrier` contained `tickets/x-3.md`. The other publish printed `Closed tickets: left for a later publish (another publish holds the list)` once, without waiting. A concurrent `retire` added x-1. The remote post-receive hook saw x-3 and x-1; only x-1 remained afterward. `test_publish_carries_pending_once` also verified retention on rejected push and an empty queue after retry.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 440 tests in 275.173s, OK.
- No interactive preview: this is a CLI concurrency regression. The tests use real Git and stub GitHub, docket and Herdr.

## Merge Danger

**Door:** two-way. Queue format unchanged. Let active publishes finish before rolling back; old code does not recognize the separate reservation.

**Blast Radius:** small

Only closed-ticket pickup and cleanup change. A queue edit lock timeout after push leaves the queue intact for inspection.

A publish that meets a retire appending at that exact moment also leaves the closed tickets for a later publish (no wait on that lock); nothing is lost.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
