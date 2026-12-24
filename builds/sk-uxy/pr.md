## Summary

The stage-log model now checks the try-it stage. A build can stop at try-it after review, return to build when you send it back, and go on to publish. Before this change, the model had no try-it state, so dropping launch.py's `('round', 'try-it')` row passed unnoticed.

```diff
 FactoryStageLog.tla
+  try-it state: review → try-it; try-it → build (send-back); try-it → publish (publish or publish visible)
+  TryItTracked invariant, checked in both TLC configs
   round's expected destination comes from the build's real position, not the row being checked
 mutants.py
+  FACTORY_STEPS loses ('round', 'try-it')
```

Tickets: sk-uxy

## Evidence

- **Before:**
  - `check.py` passed: 282 states with no faults, 1402 with one fault.
  - `mutants.py` showed `MISSED  NoFaults StartTracked: FACTORY_STEPS loses ('round', 'try-it')`.
- **After:**
  - `check.py` passes: 398 and 1758 states, no rule breaks.
  - `mutants.py` catches all 10 of 10 mutants.
- The real logging code was replayed through try-it with docket and hc stubbed: every edge was allowed. With a failed round write, the exit report's `--to build` recovers the move.
- Dropping any one try-it edge or publish row breaks a rule. Each was tested.
- No new production break was found, so `known-findings.txt` is unchanged.
- Gates at 54119ef: `scripts/check.py`, the verify-factory-stage-log check, and `mutants.py` pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** model only

No production file changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
