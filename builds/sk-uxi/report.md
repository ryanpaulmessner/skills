# sk-uxi report

## Summary
Added one standing-rule line to `skills/dispatch/brief-template.md` telling builders to create and change files with the edit or write tool, not heredocs, `cat >>`, `tee` or `sed -i` in a compound command, because the guard refuses writes it can't place. `test_prepare` now asserts the rendered brief carries the line exactly once. No guard change, no `launch.py` change.

Commit: `fecfffc` on `fix/sk-uxi-edit-tool` (base `e6353dd`). Not pushed.

## Evidence
- TDD: the new assertion failed before the template change (`test_prepare`: 1 failure), and passed after.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 716 tests OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 716 tests OK, exit 0.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Closeout gate recorded at passing HEAD `fecfffc`: `gates fix/sk-uxi-edit-tool: ok`.

## Review notes
- Standards: OK. One template line and a module constant in the same style as the other test helpers. The test constant includes the trailing newline, so the count is exact.
- Spec: OK. Brief-template line present; rendered-brief test covers it once.
- Risk: no persistence, wire format, public API, shared config, or concurrency change. The guards and `launch.py` are untouched. No findings open or fixed.
- Unverified: none that bears on the change. The 3.9 suite took about 11 minutes; the closeout gate waited on the main checkout lock (held by another session's closeout, not this build).

## Gates (closeout record, HEAD fecfffc)
```
python3 scripts/check.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
```
Result: ok.

## Processes and sessions
- No child agents, no `hc run` terminals, no `hc kill` needed.
- Background shell jobs I started (3.9 suite, closeout gate) both exited 0; none remain.

## Remaining work
None for sk-uxi. Merge note: sk-oc9 is moving fixed rules into `factory/workers/builder/worker.md` and may touch `brief-template.md`. Whichever lands second should keep this line once.

## Try it
Not user-facing. No preview, walkthrough or recording.
