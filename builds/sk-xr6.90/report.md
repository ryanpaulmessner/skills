# sk-xr6.90 — Continue Pi after a usage limit clears

## What changed

`launch.py fallback <ticket>` resumes on the current Pi model when the recorded limit error predates `reset-limit` (or the mark's timed expiry) and that model is no longer limited. Live builds send one continuation after redeeming the `resume` slot; finished builds reopen the saved session with the continuation as its startup message. Both log a `recovery` event naming the cleared model. A prior failed fallback attempt on the old turn does not block this recovery, but a duplicate recovery is refused.

`model_fallback.py` retains the reset time under the existing host-local lock. Fresh evidence still marks the limit and takes the existing fallback path; unmarked models with ambiguous error timing are left alone with a diagnostic. Provider-wide credit resets preserve independent limits. `models.md` documents the command.

## Evidence

- RED: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_launch -k limit_cleared` reproduced the original refusal (`fallback already attempted; inspect terminal before retrying`) after clearing the only listed model. A separate RED (`-k does_not_renew_old_error`) showed startup confirmation re-marking a cleared provider-wide credit limit from stale evidence after reopening.
- GREEN: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_launch -k limit_cleared` — 5 tests passed. The CLI tests exercise a live send after redemption, a saved-session reopen on the same model, a fresh limit after reset, an undated refusal, and a stale error during reopen. The live test also verifies a later build can select the cleared model and a repeat does not send twice.
- `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_launch -k fallback` — 49 tests passed during development; final full suites below reran them at the committed head. `nice -n 19 python3 -m unittest test_model_fallback -k provider_reset` (same directory) passed and checks that stale credit evidence on another provider model cannot restore the marks.
- Confirmed real input shapes read-only: Herdr reports top-level `status_ms`; a local Pi assistant message entry has an ISO `timestamp`. No real provider quota was exhausted or reset to exercise this fix.
- `docket check` in the main checkout returned valid with no errors; it reported unrelated pre-existing ticket warnings.

## Review findings

- **Standards — Ready.** The timestamp decision is separate from terminal effects. Both Pi continuation paths use the existing admitted launch/send helpers. No important or critical findings remain. No review of unrelated launch model selection.
- **Spec — Ready.** Fixed the original same-turn replay refusal and the stale-error re-mark discovered during reopen. Existing active-limit switching, slot and hold guards, and startup stage advancement remain covered by the suite. Browser checks do not apply.
- **Risk — Ready.** Reset timestamps and marks are decided and replaced under one host-local lock. The active-limit API excludes expired entries, including reset history. The provider reset and hold eligibility tests exercise the shared-state contract (proof level 4). Dated fixtures verify old and fresh error handling; actual provider billing and replenishment were not exercised. An older Dispatch writer on the same host can still prune expired entries, so use the updated CLI for both `reset-limit` and `fallback`.

## Final gate

Passing HEAD: `b63bcbe526c4599393069221a2ed17fc9791778d`, based on `6bf2d4296d6d7597ceab3854a832d8de1e998051`. Clean worktree. No remaining build work.

Ran `closeout.py gate sk-xr6.90` in Herdr terminal `t7nr` from the main checkout, with `TMPDIR=/var/tmp` and outer `nice -n 19`. Terminal exited 0:

```text
check_gate sk-xr6.90: ok
gates fix/sk-xr6.90-limit-cleared: ok
```

`builds/sk-xr6.90/gates.json` records exit 0 for these exact commands in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No interactive test terminals were started. Gate terminal `t7nr` is already finished and retained for the coordinator.
