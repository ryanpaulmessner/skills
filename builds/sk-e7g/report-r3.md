# sk-e7g, third merge round

Merged `origin/main` at `82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b` in `991d7de6d1386ff8967c6cc7a612e0b25f96ab67`. The local tracking ref had already moved beyond `9af1564` to PR 246 when the round began. No fetch, push, or child terminal. The worktree is clean.

## Conflict resolutions

- `.claude/skills/verify-factory-stage-log/FactoryStageLog.tla`: kept `StartupFailed` and `StartupFallback` alongside main's `EnterTryIt`. The model checked 608 no-fault and 2,666 one-fault states with no rule breaks.
- `skills/dispatch/scripts/launch.py`: kept main's retry instructions when `go` has already prepared a build but cannot start it, and still passed `args.model` so an explicit one-shot override keeps its semantics. Main's grant checks and both `factory_step(..., review=...)` calls remain intact.
- `skills/dispatch/scripts/test_launch.py`: kept main's rejection of a fix-round grant for `resume`, followed by the matching grant, and retained the limited-model resume regression and fresh credential directory checks. Compared test names against both parents: all 263 unioned tests remain.

The first full gate failed in two inherited main fixtures. The score fixture read `to` from a check row, and the missing-model fixture also removed runner settings. Commit `2dba71b0ebfca881ad8d1d0232187a2387405178` applies the same two fixture edits as `81919a6` (`sk-xr6.24`), as the coordinator directed. Both focused cases and both full suites then passed. No production change was needed for either failure.

## Review notes

- Standards: No blocking findings. `git diff --check` passed against the merged main. Against the brief's older base, it still flags two EOF blank lines inherited from main in the sk-lnd and sk-qpu round-two briefs.
- Spec: No blocking findings. Fake-Herdr tests cover the latest recorded model, limit-aware start, successful and failed startup fallback, explicit `go` model override, and the granted start and resume paths. Review findings and sent-back grant tests passed with the `review=` calls intact.
- Risk: No blocking findings. The matching-grant resume test verifies a new credential directory without changing the recorded Pi session; a wrong grant launches nothing. The stage model checks startup fallback and Try it in the same graph. No live provider or browser check ran. PR 250's finished-Pi recovery was not part of this merged head; the first report's integration note still applies.

## Final gates

Passing HEAD: `2dba71b0ebfca881ad8d1d0232187a2387405178`. `closeout.py gate sk-e7g` recorded all five exits as 0 in [gates.json](gates.json), in order:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py
```

```text
check_gate sk-e7g: ok
gates fix/sk-e7g-start-model: ok
```

`docket check` returned valid with zero errors and one unrelated epic warning.
