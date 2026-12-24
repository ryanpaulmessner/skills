# sk-uxi report (round 2)

## Summary
Round 2 moved the edit-tool rule out of `skills/dispatch/brief-template.md` (which no longer has Standing rules after sk-oc9, PR 230) into the builder worker body, `factory/workers/builder/worker.md`, as one standing-rule line. The rendered brief no longer carries it; the rendered prompt carries it once through the worker body.

Commits on `fix/sk-uxi-edit-tool`:
- `fecfffc` (round 1): added the line to the template and the rendered-brief assertion. Superseded by this round.
- `ab64276` (round 2): merge of `origin/main` (fetched when origin/main included PR 230). It resolved `brief-template.md` to origin's version (my line dropped) and `test_launch.py` to origin's version plus a new worker-body test. It also carries the `worker.md` line and the new test, both staged with the merge. Not pushed.

Note: `origin/main` has since advanced to `7cd1a9c` (PR 231, sk-vpo design round). Not merged again; the round asked for the merge at fetch time.

## Evidence
- Conflict in `skills/dispatch/scripts/test_launch.py` at `test_prepare` resolved to origin's worker-body assertion; no conflict markers remain.
- TDD: `test_edit_tool_rule_is_in_worker_body_once` failed before the `worker.md` line was added and passes after. It asserts the line appears exactly once as a whole line in the worker body and that the rendered brief does not carry "Create and change files".
- `test_first_prompt_starts_with_worker_body_then_brief_without_repeating_rules` passes: the line is over 40 characters, so the prompt-count check also covers it (count 1 in the rendered prompt).
- Gates, recorded with `closeout.py gate sk-uxi` at HEAD `ab64276`: `gates fix/sk-uxi-edit-tool: ok`, exit 0.
  - `python3 scripts/check.py`: ok
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: ok
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: ok
  The gate log records pass/fail only, not per-test counts. Round 1 counts at this test set were 716 tests on both Pythons.

## Review notes
- Standards: OK. The worker-body line matches the neighbouring rules' style. The test reuses `worker_body()` like its neighbours.
- Spec: OK. The line appears once in the worker body; not in the rendered brief; template untouched from origin.
- Risk: no persistence, wire format, public API, shared config or concurrency change. The line is prompt text only. No guard or `launch.py` change.
- Open findings: none.
- Unverified: the closeout record shows pass/fail, not per-test counts for this HEAD.

## Commands
Closeout gate record (exact list, in order):
```
python3 scripts/check.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
```

## Processes and sessions
- No child agents, no `hc run` terminals, no `hc kill` needed.
- The closeout gate was run as a background shell job I started; it exited 0 and none remain.

## Remaining work
None for sk-uxi. Merge note: the merge commit `ab64276` includes origin/main as of PR 230; the coordinator decides whether to merge PR 231's head before publishing.

## Try it
Not user-facing. No preview, walkthrough or recording.
