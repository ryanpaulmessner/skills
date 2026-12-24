# sk-cj7 round 2

`eeb4fd05f2f010f21df96ccb05e1566b08230d7f` on `fix/sk-cj7-gate-log`, following `f80048bf2e0d984f8c26526c16ddd4307a4e6e3e`. No push, PR or child terminals.

## Standards
Ready. Only `sync-main.py` and `test_sync_main.py` changed this round. Standard library only. No findings.

## Spec
Ready. `managed` now excludes only the additional pattern `builds/<ticket>/gate-fail-<digits>.log`. The test initially selected both `gate-fail-12.log` and `report.md`, then selected only `report.md`. No open findings.

## Risk
Important finding fixed. The previous report’s warning about automatic selection is superseded. A failed scratch `publish` wrote a log containing the probe output. I verified the file was still on disk and called the real `local_records()` selector, which returned:

```
selected: builds/x-1/loop.md builds/x-1/pr.md builds/x-1/report.md
```

No outstanding findings or build work. Coordinator owns publication and close-out.

## Final gates

- Focused `test_sync_main.py`: 17 tests OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 291 tests in 162.387s — OK.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 291 tests in 119.237s — OK.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s scripts`: Ran 5 tests in 0.137s — OK.
- `git diff --check 408db5840077fcb735f4d3eabf02a51c5c7def43...HEAD`: clean. Main checkout `docket check`: valid, no errors, 28 legacy skipped; unrelated claimed/nothing-running warnings for sk-4wr.1, sk-c7q and sk-f20.
