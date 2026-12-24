# sk-rjs build report

## Changed

- `factory/factory.yaml` declares four scorers and the recent-build benchmark under `x-house`. The pinned OFS 0.2.0 schemas define separate files for judge rubrics and replay suites, not inline deterministic measurements. The house checker rejects unknown sources and invalid benchmark references. Cost is omitted until runner decision 37's token measurements are available.
- `closeout.py retire` appends one `- Scores:` JSON line under the existing loop lock for a retired build, not for a design round. It records first-pass cleanliness, total fix rounds, minutes to first publish, and Switch/Fallback model line count. Missing observations are `null`.
- `scores.py --last N` reads the latest build in each `builds/*/loop.md`, selects the most recent retirements by their `end` timestamps, and groups by final logged harness and model. It uses saved scores where present and derives scores from older stage logs where possible. It excludes open builds and untimed legacy records. A group with switches still reflects work done across models, not a controlled comparison.

## Verification

- Factory CLI: the unknown-source test first failed because the checker returned 0 for `imaginary_clock`. After the change, all 13 factory-check tests passed. The pinned OFS schema validator independently accepted `factory.yaml` and both workers with zero errors.
- Retire CLI: the test first found no `Scores` line; after the change it found exactly one line with `false`, `1`, `12.5`, and `2` for a scripted pre-publish fix, delay, and model switches. All 12 `FactoryStageTest` tests passed. The records PR test, using real Docket document commands in a scratch checkout, found the score on the published records branch; the mockup test confirmed no score was written.
- Report CLI: the first fixture test failed against the empty report stub. Both report tests passed after implementation. They cover stored versus derived scores, correct recency and grouping, a fix after first publish, active and prior builds not counted, missing values excluded from averages, and unchanged input bytes.
- `docket check` in the main checkout returned `valid: true` with no errors and unrelated ticket warnings. No live retirement was run from the build session.

`python3 skills/dispatch/scripts/scores.py --last 20` on the worktree's real `builds/`:

```text
Recent build outcomes (builder): 20 of 20 requested builds
Grouped by final recorded harness and model. Means exclude missing scores; (n/N) shows coverage.
| Harness | Model | Builds | first_pass_clean | fix_rounds | minutes_to_publish | model_switches |
| --- | --- | --- | --- | --- | --- | --- |
| pi | anthropic/claude-haiku-5-5 | 15 | 80.0% | 0.2 | 35.7 | 0.0 |
| pi | anthropic/claude-opus-5-5 | 4 | 100.0% | 0.0 | 48.0 | 0.0 |
| pi | anthropic/claude-sonnet-5-5 | 1 | 100.0% | 0.0 | 98.1 | 0.0 |
```

This sample contains only pi builds and too few repeats outside Haiku to infer a model or harness advantage.

## Review

- **Standards — Ready.** The first full run found that `scores.py` was not registered in the isolated-import test. Added it to the existing test catalog so the CLI itself runs with `python -I` through a symlink. Both isolated-import tests and the final suites passed. No open findings. No new lifecycle or dependencies.
- **Spec — Ready.** Verified the four declared scores, the unknown-source rejection, and the grouped report against the brief. No changes to model selection, the stage graph, or Docket. Cost collection and native OFS replay are not implemented.
- **Risk — Ready.** The safety fact is that the append uses the existing loop-file lock and neither replaces existing contents nor changes what rides the code PR. The CLI test proved that the records PR carries the score, while the code PR still excludes the loop. A failed score append emits a warning without blocking retirement; a finished stage log remains usable by the report for derivation. No open Critical or Important findings. Live coordinator teardown and concurrent sibling integration were not exercised here.

## Commits and final gates

- `4b8d050f79db53f25ca6d6c3520dd97d168ada76` — score retired factory builds
- `8df969dffe445296531a10a0ad1c9dd2af957687` — register scores in the isolated import gate

All five ordered commands exited 0 at clean HEAD `8df969dffe445296531a10a0ad1c9dd2af957687`, recorded by `closeout.py gate sk-rjs` in `builds/sk-rjs/gates.json`:

```text
python3 scripts/check.py
python3 -m unittest discover -s scripts
python3 .claude/skills/verify-factory-stage-log/check.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
```

Final output:

```text
check_gate sk-rjs: ok
gates feat/sk-rjs-scores: ok
```

No build work remains. No test agents started. Plain gate terminals `t34s` and `t35k` have exited and can be removed by the coordinator.
