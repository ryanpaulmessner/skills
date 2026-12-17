## Summary

When a publish gate fails, the full output is now kept and the failing tests are named. Before, the gate ran with its output captured and nothing was saved, so a failure that passed on rerun left no record.

```diff
 closeout.py publish <ticket> --gate '<cmd>'      gate exits non-zero
-  refused: Command '…' returned non-zero exit status 1
+  refused: Command '…' returned non-zero exit status 1
+  log: <main checkout>/builds/<ticket>/gate-fail-1.log
+  FAIL: test_missing (test_probe.Probe.test_missing)
```

- The log holds the time, branch tip, exit code, command, and the whole of stdout and stderr. A second failure writes `gate-fail-2.log`; nothing is overwritten.
- Failing tests are recognised for unittest (`FAIL:`/`ERROR:`), cargo (`test … FAILED`) and ExUnit (`1) test …`), one small function each. When none matches, the last 20 lines are printed.
- A passing gate writes nothing and prints nothing new. The order of publish steps and the retry rule are unchanged.
- Failed-gate logs are local diagnostics: `sync-main.py` leaves `builds/<ticket>/gate-fail-<n>.log` out of records pull requests, because gate output can hold local paths.

## Evidence

- **Before:** three docket publishes failed a gate once under load on 2026-12-15 and passed on rerun; the failing test was never recorded.
  **After:** a real failing unittest in a scratch checkout printed:

```text
log: /tmp/tmp2b0nnxr3/demo/builds/x-1/gate-fail-1.log
FAIL: test_missing (test_probe.Probe.test_missing)
completed: check_publish, merge, documents
remaining: gates, push, pull_request
```

  The log held the full traceback. A second failed publish kept both logs, including a non-UTF-8 byte.
- With a gate-fail log on disk, the real records selector returned only `loop.md`, `pr.md` and `report.md`.
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 291 tests pass, also under Python 3.9.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Only the failure path of publish gates, plus one more excluded file pattern in the records selector. Log files stay untracked in the main checkout's `builds/` folder until someone deletes them.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
