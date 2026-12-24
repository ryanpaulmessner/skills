# sk-8jl — Ready

Commit `4873de7e456a6f03bf756fd138db74ba70f0aebe` on `chore/sk-8jl-source-hint`. No push. No test terminals started.

`scripts/check.py` reports missing folders in the source loop instead of once per reference. It prints the catalog path and a shell-quoted clone command with the expanded destination. Added two isolated CLI tests in `scripts/test_check.py` and one line under README Install. No upstream changes or fetches.

## Evidence and review against e9aa2c29c4b20a7237b4eb4d319ffaf2c510fd0f

- Standards: Ready. Python 3.9 stdlib, `-I` CLI coverage. No findings to fix or open.
- Spec: Ready. Before: two errors for two skills sharing an absent source. After: exit 1, one error (`FAIL upstream: example: source path /tmp/tmpb59gjsld/upstream skills missing; run git clone https://example.org/skills '/tmp/tmpb59gjsld/upstream skills'`). Present and valid: exit 0, summary only. No findings to fix or open.
- Risk: Ready. A separate CLI probe with an existing but empty source still returned 1 with two `matches nothing` errors and no clone hint. No catalog format changes. No findings to fix or open. Actual cloning excluded by brief.

## Final gates

- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors
- `nice -n 19 python3 -m unittest discover -s scripts`: Ran 7 tests in 0.193s, OK; filed sk-new: Review source (test output)
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s scripts`: Ran 7 tests in 0.168s, OK; same test output
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 324 tests in 136.195s, OK
- Main checkout `docket check`: valid, no errors; warning sk-4wr.2 claimed, nothing running. Commit hook separately warned sk-g3x has no Go.

No remaining build work. Coordinator owns publication and ticket close-out.
