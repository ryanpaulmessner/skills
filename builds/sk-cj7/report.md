# sk-cj7 — failed publish gates

Commit `f80048bf2e0d984f8c26526c16ddd4307a4e6e3e` on `fix/sk-cj7-gate-log`, reviewed against `408db5840077fcb735f4d3eabf02a51c5c7def43`. No push or PR. No child terminals.

`closeout.py publish` saves failed commands, exit status, document-commit tip, UTC timestamp and both raw streams beside the main checkout’s build records. It prints the path and matching test lines, or the last 20 lines in stdout-then-stderr order. Passing gates stay quiet.

## Evidence

The CLI regression first failed because the log path was absent. Separate red-to-green checks covered unittest, cargo, ExUnit and the tail boundary. Two failed publishes retained both logs, including a non-UTF-8 byte. A real failing unittest in the scratch checkout printed:

```
log: /tmp/tmp2b0nnxr3/demo/builds/x-1/gate-fail-1.log
FAIL: test_missing (test_probe.Probe.test_missing)
completed: check_publish, merge, documents
remaining: gates, push, pull_request
```

The scratch log contained the full traceback and `AssertionError: 1 != 2`. Scratch checkout removed.

## Standards
Ready. No findings. Separate recognisers, stdlib only, existing publish state machine unchanged. `python3 -I skills/dispatch/scripts/closeout.py publish --help` exited 0.

## Spec
Ready. No findings. Tests cover the requested metadata, output, numbering, summaries and quiet success. No changes to retry policy, order or retire.

## Risk
Ready. No defects found. Exclusive creation protects previous logs. A scratch failure followed by a passing retry and a call to the real records selector printed:

```
Retry: log not on published branch
Records: log selected by local_records
```

Review logs for sensitive output before running `records`: `sync-main.py:94-106` selects unignored logs automatically, without manual staging. Changing records policy is outside this ticket.

No fixes or open findings across the three axes. Remaining: coordinator publication and ticket close-out.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 290 tests in 144.440s — OK
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 290 tests in 127.013s — OK
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s scripts`: Ran 5 tests in 0.152s — OK
- `docket check`: valid, errors [], legacy_skipped 28. `git diff --check`: clean.
