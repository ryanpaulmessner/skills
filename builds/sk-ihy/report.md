## Summary

```text
closeout.py retire --step / ask.py step
  --copy or any --run without a machine → refuse before sync or filing
  otherwise → continue with existing step checks
```

Both guides now say when to add `--machine <name>`.

## Evidence

- **Before:** Both CLIs accepted commands without a machine. Five regression cases failed across `test_keep_step_command_requires_machine_before_sync` and `test_step_command_requires_machine_before_filing`.
- **After:** All 10 focused step tests passed. Retire made no calls and left the worktree intact on refusal. Ask wrote nothing. Both forwarded `--machine ryanpc` and still accepted command-free steps.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 389 tests, OK. Main checkout `docket check`: valid, 28 legacy skipped.
- No Try it: dispatch validation only, exercised with fake docket in scratch repositories.

## Merge Danger

**Door:** two-way. Reverting restores the previous validation without changing stored steps.

**Blast Radius:** dispatch. Callers supplying a command without a machine must add one before retrying.

## Review notes

Reviewed 46974f4b66ab9383a1107e474e8de68c5d986ec2...76a0aac77289cfdc1287379dab9b162f2366fe59.

- Standards: no findings. Both entry points share the check; no new dependencies or state.
- Spec: no findings. Tests cover copy, grouped run, named machines and instructions without commands.
- Risk: no findings. CLI tests verified original argument order and machine forwarding. No live owner step filed; machine availability and the raw docket CLI are outside scope. No scratch terminals started.
