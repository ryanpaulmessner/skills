# sk-nda.3 — Ready for coordinator close-out

Commit `0ead0f785bd93122d983229de311f1e52bd2ba30` on `refactor/sk-nda.3-preview-owner-var`. Reviewed `git diff 7592fbb13b1ec082ae98df910928f65d68b07e3d...HEAD`.

Devserve now takes the first nonempty owner from DEVSERVE_OWNER, FOREMAN_SESSION, then the OS username. Updated devserve guidance and integration fixture, dispatch launch and browser template, and the try-it template assertion. No changes to Wake-ups.

## Evidence and final gates

`python3 -m unittest discover -s skills/devserve/scripts -k preview_owner` against the extracted old expression: FAILED (failures=2), new only `'os-user' != 'new'`, both `'old' != 'new'`. After: Ran 1 test, OK (six subcases including empty values).

- `python3 -m unittest discover -s skills/devserve/scripts`: Ran 46 tests, OK (skipped=34).
- `DEVSERVE_INTEGRATION=1 python3 -m unittest discover -s skills/devserve/scripts`: Ran 46 tests in 71.838s, OK.
- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 24 tests, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2470/2500 tokens, 0 errors.
- `docket check` in main: `{"valid":true,"errors":[],"warnings":["stale go mark on closed ticket sk-nb2; owner can run docket check --clean-go --owner"]}`. No cleanup attempted.
- `git diff --check 7592fbb13b1ec082ae98df910928f65d68b07e3d...HEAD`: clean.

`rg -n FOREMAN_SESSION skills pi scripts README.md`:
```text
skills/devserve/scripts/test_devserve.py:103:        legacy = 'FOREMAN_SESSION'
skills/devserve/scripts/devserve:409:    return os.environ.get('DEVSERVE_OWNER') or os.environ.get('FOREMAN_SESSION') or getpass.getuser()
skills/devserve/SKILL.md:23:Set `DEVSERVE_OWNER` to name the preview owner. If it is unset or empty, devserve still accepts a nonempty `FOREMAN_SESSION` before falling back to the OS username. Main services are read-only here.
```

## Standards
No findings. Existing Python unit-test loader and environment isolation; no lifecycle changes. Ready.

## Spec
No findings. The brief explicitly requires one compatibility sentence beyond the ticket's two code matches. Dispatch now gives the new variable in both commands. Ready.

## Risk
No findings. Owner is resolved at launch, not recomputed when listed. Level 5: launched two scratch previews via IntegrationTest.cli with only the new or only the old variable, asserted the branch-to-owner mapping from `ls --json`: `{'one': 'new-only', 'two': 'legacy-only'}`. Fixture cleanup succeeded. Installed `devserve ls --json` before and after returned the same single running `devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service`, owner `try-it-sk-9ro.5`, port 4120, database `we_go_next_preview_we_go_next_e0a5cbd7d0d7`, missing=false. No changes to that preview. Cheapest recheck: focused test above. Ready.

No declined judgments or outstanding fixes. Coordinator owns publication and ticket closure. Pre-existing untracked `.pi/` left alone.
