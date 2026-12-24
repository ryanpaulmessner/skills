## Summary

A failed stage-log write now loses only that one entry, never the rest of the procedure's log. With this, the stage-log model checker finds no rule breaks at all: findings A, B and C are fixed, and `known-findings.txt` is empty.

```text
factory_step(procedure)
  retry stages this process could not log (once each, in order)  # go --self: prepare's failure is logged by launch
  plan own steps behind any still pending
  on a failed write: warn at once, naming the stage (no command)
atexit report_unlogged
  print one loop_record command per stage still unlogged, in order
```

The model gains `unlogged`, `RetryLog` and `Exit`, and `mutants.py` gains a mutant for a dropped retry. The dispatch skill now says to run the printed commands in order, before the next procedure.

Tickets: sk-xr6.10

## Evidence

- **Before:** `verify-factory-stage-log/check.py` listed 51 known findings, mostly "one failed write drops the rest of the log".
  **After:** `check: no rule breaks`, exit 0. `mutants.py`: 9 of 9 caught.
- `test_factory_step.py` has 6 tests, each written to fail first:
  - the recovery lists every skipped stage in order
  - running the recovery leaves the log on-graph
  - under `--self`, a failed `prepare` write is logged by launch's retry
  - a double failure prints both stages at exit
  - the warning names the stage without a command
- Replay of Finding C on the merged code: every step `allowed`.
- `scripts/check.py`: 0 errors. Dispatch suite: OK under the current Python and 3.9.

**Not covered:** a killed process loses the exit report. The warning printed at the moment of failure still names the stage, and the verify skill states that the model doesn't cover a kill.

## Merge Danger

**Door:** two-way

**Blast Radius:** stage log

The change is to stage-log bookkeeping only. No step is refused, and no factory edge changes. PR 216 (sk-xr6.12) edits the same verify-skill files, so whichever merges second will need its conflicts resolved.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
