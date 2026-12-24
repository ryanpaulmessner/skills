## Summary

The factory runner can now record, durably, that it tried to relay an answer to a build and that the relay was delivered. Before, the runner's loop records had only `watch`, `agent` and `result`, so after a crash between "the answerer finished" and "the build got the answer" nothing said whether the send had happened. A restarted runner could send the same answer twice or never.

```diff
 loop_record.py runner T <kind> '<json>'
   watch | agent | result
+  relay_attempt    {"relay_id": "...", "terminal": "..."}
+  relay_delivered  {"relay_id": "...", "terminal": "..."}
```

```text
- Runner: {"at": "2026-12-21T10:00:00Z", "kind": "relay_attempt", "relay_id": "answerer-7", "terminal": "t2"}
- Runner: {"at": "2026-12-21T10:00:01Z", "kind": "relay_delivered", "relay_id": "answerer-7", "terminal": "t2"}
```

- Only a successful new `relay_attempt` line allows the send. A second attempt for the same `relay_id` is refused, even for a different terminal.
- `relay_delivered` is refused without a matching attempt for the same ID and terminal.
- On restart: attempt and delivery both present means resume without sending; an attempt alone means the outcome is unknown and the build holds. A lost reply never licenses a second send.
- Both lines are checked under the loop lock and flushed to disk (`fsync`) before the command reports success. No answer text is stored.
- Decision 23 in `docs/specs/factory-runner.md` defines the records and the restart rule for relay rows 15 and 16.

`watch`, `agent` and `result` are unchanged.

## Evidence

Nothing to try by hand: runner-facing records.

- **Before:** the new tests in `test_loop_record.py` failed with `unknown runner kind` for both kinds; an unpaired delivery exited 0 instead of 2; the injected disk-sync failure raised nothing.

  **After:** `nice -n 19 env PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_loop_record` runs 69 tests, OK, at the real CLI against a scratch loop: exact fields only, duplicate and out-of-order lines refused, a changed terminal refused, and a failed sync reports no success.

Not verified: a live `hc send`, a full foreman restart, or real power loss. Foreman's record reader (`lib/foreman/runner/records.ex`) accepts only the three old kinds today and must learn these two before it emits them.

## Merge Danger

**Door:** two-way

**Blast Radius:** runner

Nothing in dispatch writes the new kinds; foreman takes them at a pin bump after updating its reader.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
