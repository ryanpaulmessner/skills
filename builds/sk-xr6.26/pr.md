## Summary

A research build you send back after its worktree and terminal were already retired now stays on the factory graph when it is prepared again. Before, the fresh prepare started from the `review` stage the log kept, and the graph had no step for it, so it was logged off-graph.

```diff
 factory.yaml  review →
   publish | try-it | close-out (research only)
+  prepare (research only: the owner sent the results back after the build was retired)
 launch.py prepare|go
+  logs review → prepare, naming the send-back review question, when that case applies
 loop_record.py stage reader
-  research label honoured only on review → close-out
+  any edge carrying x-house.ticketLabel is allowed only for tickets with that label
```

Tickets: sk-xr6.26

## Evidence

- **Before:** a research build retired with `--review`, sent back and prepared fresh logged `review → prepare` as off-graph.
- **After:** every step of that run is allowed; a code ticket taking `review → prepare` is still logged off-graph. The 5 research stage tests pass.
- **Model:** 910 NoFaults and 3,408 OneFault states, no rule breaks. Mutants catch deleting the edge, deleting its research label guard, and skipping the prepare log step.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** stage logs of research builds prepared again after Send back

Code builds' send-back path is unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
