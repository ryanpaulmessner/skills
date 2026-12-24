# sk-e7g, merge round

Merged `origin/main` at `3691102b10ef62e909077265bbf85933771043df` into `fix/sk-e7g-start-model`. The standalone merge commit is `c1181facf4c631e3d695b034a4297a4f368428d2`. The worktree is clean. No fetch, push, or child terminal.

## Conflict resolutions

- `skills/dispatch/scripts/launch.py`: kept main's review and sent-back steps, structured restart recovery, and credential-free launch wrapper. Main's `fallback` event still records the confirmed model switch even if pinning or continuation fails. The new stage step runs only after continuation succeeds, outside the loop lock and after the event. Agy's limit-only path does not advance the stage. The latest-switch and limit-aware model picker remain in place.
- `.claude/skills/verify-factory-stage-log/FactoryStageLog.tla`: kept the startup failure and recovery actions alongside main's review-start and parameterized round actions.
- `.claude/skills/verify-factory-stage-log/FactoryTables.tla`: regenerated from the combined startup, review-start, and sent-back rows.
- `.claude/skills/verify-factory-stage-log/mutants.py`: kept the startup-fallback mutant and both main review mutants.

`skills/dispatch/scripts/test_launch.py` auto-merged but left main's `first_gh_dir` assertion outside the new helper's scope. The helper now returns that directory. Both ordinary and limited-model Pi resume verify a fresh credential-free environment. The file retains every test name from both parents.

## Evidence and review

- **Standards:** No open Critical or Important findings. The stage move uses `FACTORY_STEPS`. The whitespace check against merged main passed. Against the brief's older base, it still reports two blank lines at EOF inherited from main in `builds/sk-lnd/brief-r2.md` and `builds/sk-qpu/brief-r2.md`.
- **Spec:** The focused CLI checks cover the recorded Opus switch, limited Sonnet skip, unchanged restart, and one startup `prepare → build` transition. Main's explicit recovery fields, late fallback event, and credential isolation remain covered. No tests were dropped. PR 250's finished-Pi recovery was not part of this merged head; the integration note in the first report still applies.
- **Risk:** The fallback event and stage move have separate proof points. A failed pin records the event at `prepare` but sends no continuation and leaves the stage unchanged. A successful continuation advances once even when the native provider error spans two lines. That regression failed with zero stage moves before the fix; stage evidence now names the terminal and model, while the event retains the provider error. The stage model checked 540 no-fault and 2,478 one-fault states with no rule breaks. No live provider or browser check ran.

## Final gates

Passing HEAD: `c1181facf4c631e3d695b034a4297a4f368428d2`. `closeout.py gate sk-e7g` recorded all five exits as 0 in [gates.json](gates.json), in this order:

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

`docket check` returned valid with no errors and one unrelated epic warning.
