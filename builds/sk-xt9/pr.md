## Summary

Coordinators get one command to record a model switch, a new coordinator after a restart, or a recovery note in a build's `loop.md`, instead of editing the file by hand.

```text
loop_record.py update <ticket> [--model provider/model] [--coordinator <hc address>] [--recovery "<note>"]
  run from the ticket repo main checkout
  check --model against pi --list-models, --coordinator is a live hc terminal, note is one line
  lock loop.md (same lock as launch.py), check it is this ticket's valid record
  append only:  - Switch model: …   - Switch coordinator: …   - Recovery: …

loop_record.read
  Model       ← latest of Restart model / Fallback model / Switch model, else Model
  Coordinator ← latest Switch coordinator, else Coordinator
```

`models.md` (usage limits, in-session switches) and `recovery.md` (after a coordinator restart) now name the command and say never to edit `loop.md` by hand. `Fallback model:` lines from the sk-vce build read correctly in either merge order.

Tickets: sk-xt9

## Evidence

- **Before:** on 2026-12-17 the coordinator appended a second `- Coordinator:` and `- Model:` line to three loop records by hand. `docket doc show loop` rejected them and the sk-hsb build could not record its gates.
  **After:** `test_loop_record.py` covers two model switches (latest wins, one `- Model:` line), two coordinator changes, recovery notes, mixing with `Fallback model:` and `Restart model:` lines, bad input leaving the file untouched, lock contention, refusal from a worktree, and running through a symlink with `python3 -I`. One test runs the real `docket doc show loop` on an updated record: it accepts it and `loop_record.read` returns the latest model and coordinator.
- Five fresh read-only Pi sessions reading the edited docs all gave the exact `loop_record.py update` command for a model switch with an error and for a coordinator restart.
- Gates: the full dispatch suite on the current Python and on Python 3.9, and `scripts/check.py`.

Nothing to try by hand: the command runs the next time a build switches model or a coordinator restarts.

## Merge Danger

**Door:** two-way

**Blast Radius:** loop records

Only appends new line kinds that docket keeps as unknown fields. Existing records read the same until a switch is recorded.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
