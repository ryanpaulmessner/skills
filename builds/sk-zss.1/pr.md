## Summary

The factory now holds the merge-types table from the approved merge-types spec, plus the paths that are always protected. Each build's stage log records the head commit at review and at publish, so docket can tell whether the gate and review passed at the current head.

```diff
 factory/factory.yaml x-house
+  merge-types:
+    protectedPaths: [agents/claude-hooks/, pi/house-guard/, factory/, .factory/]
+    types: production | personal | prototyping   {owner_approve, review, gate: full | builds-and-tests}
 scripts/check_factory.py
+  _check_merge_types: production with owner_approve true; every type has the three fields; all four protected paths listed
 loop_record.py / launch.py factory_step / closeout.py publish
+  build→review and review→publish entries carry head: <full sha>
```

Tickets: sk-zss.1

## Evidence

- `test_check_factory.py`: the table passes. The check fails on a missing field, a bad value, a missing `production` or a missing protected path.
- `test_loop_record.py`: `head` appears only on the two moves, only as a full SHA, and older entries without it still parse.
- `test_factory_step.py`: the head is recorded on the right moves and kept through a retry and in the printed recovery command. A missing head gives a warning.
- `test_closeout.py`: publish records the branch head.
- `verify-factory-stage-log`: the check and mutants pass. `scripts/check.py`: 0 errors. Both test folders pass on both Pythons.

A fix round's correct→review move carries no head. If docket's verdict needs it, sk-zss.2 adds it.

No Try it: data and checks only.

## Merge Danger

**Door:** two-way

**Blast Radius:** factory check

Every commit runs the factory check, and every build writes the new stage-log field. Both are additive.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
