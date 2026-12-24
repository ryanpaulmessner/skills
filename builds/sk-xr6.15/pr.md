## Summary

`loop_record.py runner` records the facts only the factory runner has in the build's `loop.md`, as `- Runner:` lines: what its table would have done, which agent it started, and what came back (runner spec decision 23). `tally` counts watch agreement, which phase W's go/no-go reads (decision 29). The foreman watch ticket consumes this format.

```diff
 loop_record.py
+  runner TICKET watch|agent|result 'JSON'   → one "- Runner: {kind, at, …}" line, under the loop lock
+    watch:  entry_at, from, coordinator_to, runner_to (null = no row), agree, facts, runner_version, factory_digest
+    agent:  worker, harness, model, terminal, round, head, inputs
+    result: worker, path, outcome
+    unknown kind, missing or extra field, wrong type → refused, nothing written
+  parse_runner_log                          reads them in file order
   parse_stage_log, current_stage            unchanged: Runner lines never move the stage
+  tally: watch agree / disagree counts, and no-row cases with their tickets
```

Tickets: sk-xr6.15

## Evidence

- **Before:**
  - a watch append wrote nothing (`0 != 1`)
  - agent and result were refused as unknown kinds
  - tally had no watch count
- **After:** all `test_loop_record` tests pass. The eight Runner tests cover:
  - each kind's exact fields
  - refusals that write nothing
  - lock contention
  - a stage log that stays unchanged
  - older records that parse and tally as before
- Gates at a06126e: `scripts/check.py`, the verify-factory-stage-log check, and the dispatch suite on both Pythons, all pass.

Paths in `result.path` and `agent.inputs` are stored as given. Callers pass `~/…`, as dispatch does once sk-cez lands.

## Merge Danger

**Door:** two-way

**Blast Radius:** loop records

A new line kind that existing readers skip.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
