# sk-xki report: typed hold and recovery events

## What changed

No new commit in this session. The branch already had `bb9922e Require typed hold and recovery events (sk-xki)` on top of base `6bf2d42`. I checked that commit against the brief rather than rewriting it. It:

- `skills/dispatch/scripts/loop_record.py`: `record_event` no longer takes `legacy`; `hold` and `recovery` always require their typed fields. `main()` refuses `--event hold` and `--event recovery` with `--event hold is no longer accepted; use loop_record.py event <ticket> hold` (and the same for `recovery`) before anything is appended. `--event needs-coordinator` still goes through the same `record_event` as the positional form. Old rows still parse.
- `skills/dispatch/SKILL.md` → Factory: one **Stage-log commands** section with the positional forms (`hold --cause --state --fact`, `recovery --outcome [--resume-at]`, `hold-recovery`, `fallback`, `needs-coordinator`, `stage`). `go-queue.md` and `recovery.md` link to it.
- `skills/dispatch/scripts/test_loop_record.py`: typed hold/resume round-trip, legacy refusals for hold and recovery, legacy needs-coordinator equivalence, old legacy rows read back beside typed ones.

Callers: `launch.py` `factory_event` already uses the positional form (its failure fallback prints `event <ticket> <event> --foreman … --key=value`). `closeout.py`, `go-state.py` and the other scripts call `record_event` or `factory_event` through Python with typed fields. No script calls `--event` for hold or recovery. `grep -rn -- '--event' skills/dispatch/*.md` returns nothing.

## Evidence

- `cd skills/dispatch/scripts && python3 -m unittest test_loop_record`: 79 tests, OK.
- Red check: the branch's `scripts/` tree with base `loop_record.py` and the branch's tests: `test_event_refuses_legacy_hold_without_appending` and `test_event_refuses_legacy_recovery_without_appending` fail (2 failures). The typed-hold tests pass on base too, because the positional form already existed there.
- Gates at HEAD `bb9922ee4c305a26f65024e6f3192dcc5890da3c` (`closeout.py gate sk-xki`, run from the main checkout with `TMPDIR=/var/tmp`, recorded in `builds/sk-xki/gates.json`). All exit 0:
  1. `python3 scripts/check.py`
  2. `python3 .claude/skills/verify-factory-stage-log/check.py`
  3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  4. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  5. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  6. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  7. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- First gate attempt (terminal t7r8) was refused: `closeout.py gate` must run from the main checkout root. Re-run from `~/dev/utils/skills` in terminal t7r9 passed. Script: `/tmp/claude-1000/s/977285447782/scratchpad/gate-sk-xki.sh`.

## Review findings (code-review, run inline)

- **Standards:** no Critical or Important. The diff keeps the file's plain-function style. It adds no stateful feature, so the state-machine rule does not apply.
- **Spec:** every brief item holds (typed hold and recovery rows, legacy refusal naming the positional command, legacy rows still parse, no `--event` instruction in `skills/dispatch/*.md`, gates pass).
- **Risk (stage log is persisted):** the change is additive for reads. The only behaviour change for writers is that a legacy `--event hold|recovery` is now refused with a message, not silently written. Nothing in the repo still does that. Any coordinator still holding the old SKILL text gets a refusal naming the right command.
- **Open, Minor, not changed:** `loop_record.py` does not check `resume_at` against the factory runner states. `validate_result.py` does that for recovery results. Foreman's rule ("a resume_at the factory table allows") can therefore still see a row it won't clear if a coordinator writes a state the table doesn't have. Out of this brief's scope; worth a ticket in the main checkout.

## Remaining work

None for sk-xki's brief. Coordinator owns publication.

## Commits

- Branch tip: `bb9922ee4c305a26f65024e6f3192dcc5890da3c` (pre-existing, not authored here). Working tree clean.

## Gate output

`check_gate sk-xki: ok`; `gates fix/sk-xki-typed-events: ok`.
