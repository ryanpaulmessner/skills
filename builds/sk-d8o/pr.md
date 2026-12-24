## Summary

A design pack now runs the state-machine model check itself instead of leaving an owner step to run `/statechart`.

```diff
 design-pack step 2, for each new or changed machine:
-  follow ../statechart/SKILL.md
+  run ../statechart/scripts/statechart yourself
+  never ask the owner to run /statechart or file a step for it
+  put chart.mmd, rules checked, broken-rule paths, scratch path, rerun command in the pack
 statechart SKILL.md:
+  /statechart stays user-invoked for standalone use; design-pack runs the script directly
-  no toolchain → draw the Proposed diagram by hand
+  no toolchain → ask the owner to install it and wait (matches design-pack)
```

`disable-model-invocation: true` stays, so the always-on token budget is unchanged (2469/2500).

Tickets: sk-d8o

## Evidence

Nothing to try by hand until the next design pack with a state machine.

- **Before:** on 2026-12-18, docket-chat filed owner step sk-s-e0e662015cca9b4d on sk-xr6 to run `/statechart`. In live tests, 10 Pi sessions on the old text all had to reconcile the conflict between `flow`, `statechart` and `design-pack` before deciding.
  **After:** 5/5 sessions given a two-machine design pack went straight to zero owner steps, citing the new rule. They took 45s against 1m6s before.
- The agent ran `scripts/statechart` itself on two sample machines. Both passed, for example `TLC reached 5 states and 7 steps … Rules that hold: NeverPaidAfterCancel, NoDeadlock`.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Skill text only. A host without the TLA+ toolchain now stops and asks instead of drawing by hand.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
