## Summary

The factory now declares the runner's per-build machine under `x-runner`, as decision 20's 39 rows in spec order. The factory check refuses a machine that breaks the runner house rules. Nothing outside `x-runner` changes.

```diff
 factory/factory.yaml
+x-runner:
+  initial: waiting
+  stages: {prepare: [briefing, launching], design: [...5], build: [building], review: [reviewing], ...}
+  end_states: [done, abandoned]
+  interrupts: {asked: return_to, held: return_to}
+  rows: - {from, event, source, guard, via?, to, effects}   # 39, guards and effects named only
 scripts/check_factory.py
+  every runner state held by exactly one stage, or an end state
+  asked and held are interrupts, never a stage's own state
+  every cross-stage row is on a blueprint edge (abandon only through x-house.abandon)
+  every blueprint edge has a row
+  runner-sourced rows carry the clear guard
```

Tickets: sk-xr6.14

## Evidence

- **Before:** fixtures for each rule exited 0: an unowned state, a state held twice, a stage-owned interrupt, a row with no edge, an edge with no row, and a missing `clear`.
- **After:** each fixture exits 1 with a message naming the rule. 29 tests pass. An internal move can't cover a self-edge, and abandon can't stand in for the close-out edge.
- `check_factory.py` on the real factory: 11 stages, 0 errors. The rows matched decision 20's 39 rows, in order, for origin, destination, event and source.
- The standard YAML parser and the house parser agree. With `x-runner` removed, the manifest equals the base.
- Gates at 9d18c87: `scripts/check.py`, `unittest -s scripts`, and the verify-factory-stage-log check all pass.

The approval-kind rule is sk-uht's (PR 244). Row 35's fault causes are treated as world observations. The runner generator (fm-0v5.2) must honour that, the recovery guard and `return_to`. No Try it: data and checks only.

## Merge Danger

**Door:** two-way

**Blast Radius:** factory check

Every commit runs the factory check, and the rows are the contract the foreman runner is generated from.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
