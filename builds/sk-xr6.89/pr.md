## Summary

Foreman's watcher can now record a comparison it skipped because its copy of the factory table is out of date. The tally counts those separately, so skips no longer vanish from the agreement count. Raised by the foreman coordinator (fm-0v5.25): `loop_record.py runner … watch` accepted only a boolean `agree`, so the watcher wrote nothing when it skipped.

```diff
 loop_record.py runner <ticket> watch {…, agree: bool}          unchanged
+loop_record.py runner <ticket> watch_skipped {stage_index, table_digest, live_digest, reason}
+  digests: 64 lowercase hex and different; stage_index >= 0; invalid records append nothing
 loop_record.py tally
+  runner watch skipped: N not comparable   (JSON: watch.not_comparable)
 docs/specs/factory-runner.md: documents both
```

Tickets: sk-xr6.89

## Evidence

- **Before:** `unknown runner kind watch_skipped`.
- **After:** a `watch_skipped` record round-trips. A missing or equal digest, a negative index or a malformed record is refused and appends nothing. Old `watch` records are unchanged. `tally` counts skips separately and leaves the agreement streak alone.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** runner records and `tally` output

A new record kind only. Foreman's coordinator has the exact fields to send.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
