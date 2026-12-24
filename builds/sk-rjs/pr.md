## Summary

The factory declares how builds are scored. Each retired build's record carries its scores, and a small report compares them by harness and model, so a switch of model or harness is judged on evidence across builds, not impressions.

```diff
 factory/factory.yaml x-house
+  scorers: first_pass_clean, fix_rounds, minutes_to_publish, model_switches (each with a known source)
+  benchmark: recent builds
 scripts/check_factory.py
+  refuses a scorer with an unknown source, or a benchmark naming an unknown scorer
 closeout.py retire
+  appends one "- Scores: {json}" line under the loop lock (not for a design round); missing values are null
 skills/dispatch/scripts/scores.py --last N
+  read-only over builds/*/loop.md; groups retired builds by final harness and model; derives scores for older logs
```

Tickets: sk-rjs

## Evidence

- **Before:** the checker accepted `imaginary_clock`, retire wrote no scores, and the report was empty.
- **After:**
  - 13 factory-check tests pass, and the pinned OFS schema accepts the factory.
  - A scripted retire writes `false, 1, 12.5, 2`.
  - The records PR carries the score, while the code PR still excludes `loop.md`.
  - A mockup round writes no score.
- `scores.py --last 20` on this repo's real builds:

```text
| Harness | Model | Builds | first_pass_clean | fix_rounds | minutes_to_publish | model_switches |
| --- | --- | --- | --- | --- | --- | --- |
| pi | anthropic/claude-haiku-5-5 | 15 | 80.0% | 0.2 | 35.7 | 0.0 |
| pi | anthropic/claude-opus-5-5 | 4 | 100.0% | 0.0 | 48.0 | 0.0 |
| pi | anthropic/claude-sonnet-5-5 | 1 | 100.0% | 0.0 | 98.1 | 0.0 |
```

  These are too few builds outside Haiku to conclude anything yet. Today's Sol builds join the report as they retire.
- Gates at 8df969d: `scripts/check.py`, `unittest -s scripts`, the verify-factory-stage-log check, and the dispatch suite on both Pythons all pass.

Cost isn't scored until the runner records tokens (runner decision 37).

## Try it

```sh
python3 ~/dev/utils/skills/skills/dispatch/scripts/scores.py --last 20
```

You should see a table like the one above.

## Merge Danger

**Door:** two-way

**Blast Radius:** retire

Retire appends one line, and a failed append only warns.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
