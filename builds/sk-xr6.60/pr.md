## Summary

The stage-log model check now fails if someone puts the old "restart only an untouched build" rule back into the model. The model already allowed restarting a build that has commits, matching `launch.py restart`, but nothing showed the old rule would be noticed if it returned: the safety rules never required a restart to stay possible.

```diff
 FactoryStageLog.tla
+RestartAfterWork ==
+  (a confirmed build with commits, no PR, report still owed) => ENABLED Restart

 mutants.py
+  NoFaults RestartAfterWork: Restart requires ~commits again     -> must be caught
```

- The new rule is checked in the no-fault configuration only.
- The mutant edits a temporary copy of the model, not the file in the checkout; `check.py` gained an optional `model` argument for that.
- No dispatch code, existing rule, bound, known finding or sync commit changes.

## Evidence

Nothing to try by hand: a model check.

- **Before** (mutant added, rule not yet): `python3 .claude/skills/verify-factory-stage-log/mutants.py` exited 1 with `MISSED NoFaults RestartAfterWork: Restart requires ~commits again`.

  **After:** the mutant is caught as `NoFaults | RestartAfterWork | build is building | log says build`; every other mutant is still caught.

- `python3 .claude/skills/verify-factory-stage-log/check.py` on this head: 909 and 3,309 states, only the known findings, exit 0.
- The tracked model file was byte-identical before and after the mutant run.

## Merge Danger

**Door:** two-way

**Blast Radius:** local

Only the repo's own model check changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
