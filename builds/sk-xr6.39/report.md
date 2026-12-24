# sk-xr6.39 build report

## What changed

`factory/factory.yaml` and decision 20 in `docs/specs/factory-runner.md` now say to run `closeout.py regate` once per failed merge and use its result to choose row 29 or 30. Neither row runs regate as an effect. The checker validates the shape of effect lists, not the effect or fact vocabulary; no checker or test changes were needed. Foreman and the dispatch scripts were not changed.

### Exact before and after for foreman

Before (`factory/factory.yaml`, rows 29–30):

```yaml
    - from: merging
      event: merge_failed
      source: runner
      guard:
        - clear
        - regate_passes
      to: merging
      effects:
        - regate
        - approved
    - from: merging
      event: merge_failed
      source: runner
      guard:
        - clear
        - regate_fails
      to: reviewing
      effects:
        - log_review
        - start_reviewer
```

After:

```yaml
    # 29-30: run closeout.py regate once per merge_failed event, before choosing a row.
    - from: merging
      event: merge_failed
      source: runner
      guard:
        - clear
        - regate_passes # uses the shared closeout.py regate result
      to: merging
      effects:
        - approved
    - from: merging
      event: merge_failed
      source: runner
      guard:
        - clear
        - regate_fails # uses the shared closeout.py regate result
      to: reviewing
      effects:
        - log_review
        - start_reviewer
```

## Evidence and final gate

Commit and passing HEAD: `49d2b17cc3c63829b164fa934f522a88d42ea7d5`. The worktree is clean. The factory checker reported 11 stages, 9 workers, 0 errors; all 36 focused checker tests passed. `docket check` returned `valid: true` with no errors and existing ticket warnings.

`closeout.py gate` ran from the main checkout under `nice -n 19` in Herdr terminal `t572`. `hc wait t572` returned exit 0. The `gates.json` receipt records these exact commands in order, all exit 0:

1. `python3 scripts/check.py`
2. `python3 -m unittest discover -s scripts`
3. `python3 .claude/skills/verify-factory-stage-log/check.py`
4. `python3 .claude/skills/verify-factory-stage-log/mutants.py`

Final output:

```text
check_gate sk-xr6.39: ok
gates fix/sk-xr6.39-regate-fact: ok
```

## Review findings

- **Standards — Ready.** No findings. The guard annotations follow the existing row convention; no new schema or abstraction. No implementation beyond the diff was judged.
- **Spec — Ready.** No findings. The two guard inputs, one regate call, and unchanged `approved` and review effects match the ticket and design pack. Foreman's runtime is outside this build's scope.
- **Risk — Ready.** No findings. A probe with `check_factory.parse_yaml_mapping` compared the full base and changed manifests and asserted equality after dropping only `regate` from row 29's base effects. Output: `Parsed factory delta: row 29 effects change from [regate, approved] to [approved]; all other data unchanged.` The stage-log check and mutants passed. Foreman's pin and runtime were not tested in this checkout.

No findings required fixes. No remaining build work. `t572` has exited; no test-agent sessions were started.
