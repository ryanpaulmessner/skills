## Summary

Coordinators now log holds and recoveries with typed fields that Foreman's watcher can follow. The dispatch docs told coordinators to use `loop_record.py event <ticket> --event hold|recovery`, which wrote rows without `outcome` or `resume_at`. On 2026-12-23 that made the watcher read sk-xr6.78 and sk-xr6.88 as held forever, and it filed eight false disagreement bugs.

```diff
 loop_record.py event <ticket> …
-  --event hold|recovery   writes an untyped row
+  --event hold|recovery   refused: "use loop_record.py event <ticket> hold"
   hold --cause --state --fact            unchanged (typed)
   recovery --outcome [--resume-at]       unchanged (typed)
 SKILL.md → Factory: one Stage-log commands section with the typed forms
 go-queue.md, recovery.md: link to it
```

Tickets: sk-xki

## Evidence

- **Before:** with the base `loop_record.py`, the two refusal tests fail: the legacy hold and recovery were appended.
- **After:** both are refused without appending. A typed hold and recovery round-trip. Old legacy rows still read back beside typed ones (79 `test_loop_record` tests).
- **Callers:** no script calls the legacy form. A search of `~/.claude/hooks`, docket, foreman and dotfiles finds no `--event hold|recovery`.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** hand-logged stage-log events. An old instruction now gets a refusal naming the typed command, instead of silently writing a row the watcher misreads.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
