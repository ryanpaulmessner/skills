# sk-xr6.13 — build report

Commit `87badd14bf82246b301403bf766910b81ea17ad2` on `feat/sk-xr6.13-events`, reviewed against `178f10dbea0a016088b58b4fd1da929d0f98ab14`. Worktree clean. No push or PR.

## Changed

- `skills/dispatch/scripts/loop_record.py`: `event <ticket> hold` and `event <ticket> recovery` append decision-22 fields to the existing stage log. Unknown causes and invalid recovery outcomes are refused. Legacy `--event` invocations and old rows still work.
- `skills/dispatch/scripts/launch.py`: `review-start` records review at entry and is safe to repeat. Publish still supplies review lazily when omitted. `round --sent-back --from <file>` returns review to build; the default returns findings to correct. Restart and resume log a structured recovery; usage-limit holds carry their cause and fact; a confirmed fallback is recorded even if pinning or continuation fails.
- `skills/dispatch/scripts/closeout.py`: retire logs each newly set dependency hold in the primary loop before retiring, with cause `owner` and a fact naming the waiting ticket, dependency and reason, as agreed. Updated coordinator docs and the verification model; no factory graph change.

## Evidence

- Red → green through the CLI fixtures: the old event CLI rejected positional holds, review-start and --sent-back were unrecognized, and automatic hold/recovery and late fallback evidence were missing. Focused run: 57 tests, `OK`. Existing lazy publish and default fix-round assertions still pass.
- In a scratch CLI fixture, review was already in the log before publish ran: entry `2026-12-19T21:51:54Z`, exit `2026-12-19T21:51:56Z`. Normal close-out did not rewrite the review entry. Fixture only; the five watched production builds in acceptance 14 have not happened here.
- Stage-log model: 530 no-fault and 2,450 one-fault states, zero invariant breaks. `python3 .claude/skills/verify-factory-stage-log/mutants.py` caught all 11 mutants, including removal of review entry and the sent-back transition.

## Review notes

- **Standards — Ready.** Stage moves extend `FACTORY_STEPS`; event validation and writes reuse the existing append lock. Diff whitespace check passed. No open Critical or Important findings.
- **Spec — Ready.** Verified decision-22 fields, no changed stages for events, explicit review and lazy fallback, both round outcomes, and the retire hold. Out of scope: runner/worker changes and production watch data.
- **Risk — Ready.** The load-bearing compatibility fact is that new events are additive JSON rows, not stage changes; CLI tests proved an old row still parses unchanged after the append and docket stage is unchanged, and the parser read 398 rows across 52 existing stage logs. Regression checks covered fallback after confirmed model switch but failed pin, and retire logging before the stage ends. Concurrent procedures on a single ticket are still outside the model; no live provider or owner action was exercised.

## Final gates

Post-commit gate run in the assigned worktree, driven from `~/dev/utils/skills` with `python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.13` and these repeated `--gate` values in order:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Exit 0: `check_gate sk-xr6.13: ok` and `gates feat/sk-xr6.13-events: ok`. All four entries in `builds/sk-xr6.13/gates.json` show exit 0 at tip `87badd14bf82246b301403bf766910b81ea17ad2`. `docket check` returned valid with no errors (unrelated existing warnings). Gate terminal `t31t` exited; no interactive test sessions or previews were started.

No remaining build work. Production watch is a later rollout check, not claimed by this report.
