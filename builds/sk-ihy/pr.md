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

**Door:** two-way

Reverting restores the previous validation without changing stored steps.

**Blast Radius:** small

Callers supplying a command without a machine must add one before retrying.

**Not verified:** a real refused step; the next owner step with a command is the first. A step filed directly with `docket step create` is not covered; only these two entry points are.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
