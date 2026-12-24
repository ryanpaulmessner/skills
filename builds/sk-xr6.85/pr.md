## Summary

The factory runner's answer relay can record what it answered and where the answer goes in typed fields. Foreman's answer relay (fm-0v5.8) packed a digest and a docket question id into the receipt's free-text `outcome`, and read the build terminal to answer from a `Relay target:` line in evidence text by regular expression.

```diff
 loop_record.py runner <ticket> result {worker, path, outcome}
+  optional digest: sha256 of the result file (64 lowercase hex)
+  optional question_id: the docket question, when the owner answered
 validate_result.py
+  answerer-packet <file>: relay_target {address, cwd (absolute), pid > 0, created_ms > 0}, no other keys
 docs/specs/factory-runner.md: both documented; outcome carries no packed values
```

Tickets: sk-xr6.85

## Evidence

- **Before:** a `result` line with `digest` and `question_id` was refused as `unexpected fields for result: digest, question_id`, and there was no packet validator.
- **After:** both fields round-trip alone and together; a bad digest or question id is refused and appends nothing; old plain and packed receipts still validate. A packet with a complete `relay_target` validates without any evidence line; a missing field, a bad type, a relative `cwd` or an extra key is refused.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.
- Raised by the foreman coordinator from fm-0v5.8.

## Merge Danger

**Door:** two-way

**Blast Radius:** runner `result` lines and answerer packets

Optional fields and a new validator only; existing callers are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
