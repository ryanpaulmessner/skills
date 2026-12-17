# sk-qvy — fixture regression green; house-guard blocked on baseline

Branch `fix/sk-qvy-preview-rows`, base `62e351f3451e7ed0723fa45ef65955e9c4614d01`, commit `fbff4865d80d5ad58c53eacc42c1a4f28db6b019`. Only pre-existing untracked `.pi/` remains. No push or ticket changes.

`skills/devserve/scripts/test_integration.py` now filters the global `ls --json` previews by `row['app'] == self.app`, preserving order and both backends. No CLI changes. `skills/devserve/scripts/test_preview_rows.py` calls both actual fixtures' rows methods without service setup, with a fake CLI returning `scratch12` first, then two `scratch1` rows (tmux and systemd). Checks count, exact rows, ports, cleanup unit list, foreign-only after cleanup and empty listing.

## Evidence (DEVSERVE_INTEGRATION unset)

`python3 -m unittest discover -s skills/devserve/scripts -p test_preview_rows.py`
- Before: IntegrationTest and TmuxIntegrationTest each `AssertionError: 3 != 2`; `Ran 1 test in 0.002s`, `FAILED (failures=2)`.
- After: `Ran 1 test in 0.000s`, `OK`.

Other checks:
- `python3 -m unittest discover -s skills/devserve/scripts`: `Ran 43 tests in 0.008s`, `OK (skipped=33)`.
- `python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 18 tests in 2.011s`, `OK`.
- `python3 scripts/check.py`: `68 skills, always-on ~2468/2500 tokens, 0 errors`.
- `docket check`: `{"valid":true,"errors":[]}`. `git diff --cached --check`: clean.
- `node pi/house-guard/test.ts`: `32 FAILED`. Same 32 failures and exit 1 on an isolated archive of `pi/house-guard` from the base commit: two `docket help dep rm` allow cases blocked as bare rm; 30 expected PR merge blocks failed. Left unrelated guard and external hooks untouched. Coordinator: resolve baseline separately and rerun before calling all checks green.

## Unproven

No real services or databases exercised. A disposable systemd/tmux/PostgreSQL environment with an unrelated preview is still needed to verify the full live suite, actual registry ordering and backend selection, port allocation/exhaustion, lifecycle and cleanup/GC, and that unrelated resources survive. The fixture regression checks rows visible to consumers, not the effects of real commands. No operator decision on the filter needed.
