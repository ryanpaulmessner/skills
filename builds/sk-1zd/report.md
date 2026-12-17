# sk-1zd — Ready for coordinator verification

Commit `0d5c21c5830d95dd2443842d6e2b9ab3c61f3226` on `fix/sk-1zd-blocked-by-accounted`. No push. No child terminals.

`go-state.py` reuses the stalled read by ticket ID. Open Go tickets accounted `blocked_by` no longer trigger hidden marks. `stalled` entries carry docket's `root` and `why` when present. `go-queue.md` distinguishes approved blockers from stalled roots. No hook changes.

## Evidence

`nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py` with `-k approved_blocker` failed twice before the fix: exit 3 instead of 4; the mixed no-row case returned a-1 and a-2 instead of only a-2. No-row alone already worked. With `-k stalled_go_mark` the listed ticket lacked root and why before enrichment. Final focused run: 30 tests OK. The live main checkout had no stalled example; confirmed fields in docket-core/src/stalled.rs and docket-cli/tests/stalled.rs. New accounting exercised via fake docket.

## Standards
Ready. No findings fixed or open. Three scoped files, existing CLI seam, no duplicate docket read. Declined: none.

## Spec
Ready. No findings fixed or open. Exact JSON and exits cover accounted, stalled and missing rows; deferred behavior retained. Declined: none.

## Risk
Ready. No findings fixed or open. Dispatch and orient consume the list; extra stalled fields are additive. A separate fake-docket probe with a deferred ticket and conflicting blocked_by row returned `3` and the deferred entry. Docket's own classification accuracy is outside scope; an incorrect blocked_by can suppress a real issue.

## Final gates
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 246 tests in 99.885s, OK.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 246 tests in 73.484s, OK (standalone rerun after combined command timed out).
- `git diff --check`: clean. Main `docket check`: valid, errors [], legacy_skipped 28; unrelated warning `sk-rpu: claimed, nothing running`.

Remaining: coordinator verification, publication and ticket close. No product work outstanding.
