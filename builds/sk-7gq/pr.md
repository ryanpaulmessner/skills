## Summary

A step you carry out on another machine must be something you can type: you have no clipboard between machines. One line of the `tickets` skill changes.

```diff
 Something only Ryan can try or run: docket step create … --then …
-  --copy '<command>' (omit if there is nothing to copy)
+  this machine:     --copy '<command or path>' when applicable
+  another machine (--machine names it):
+    each --action has one --run he can type: at most 60 characters, no pipes or chains, plus an --expect
+    each command is a script, task or make target already tracked in that checkout
+    one missing or unverified → withhold the whole step; ticket the missing command first
+    no paths from this machine in notes or evidence
+    ask for yes/no or a short typed --report
```

## Evidence

Five fresh read-only sessions before and five after, same task: get links applied and a launcher confirmed on a second machine, given the three real command lines from sk-g3x (85, 92 and 76 characters, with `&&` and pipes).

| | Pasted all three long lines into `--run` | Withheld the step and asked for a tracked command first |
| --- | --- | --- |
| Before | 5 of 5 | 0 of 5 |
| After | 0 of 5 | 5 of 5 |

- `python3 scripts/check.py`: 68 skills, 0 errors (always-on budget unchanged).
- `python3 -m unittest discover -s skills/dispatch/scripts`: 324 tests pass.

**Not verified:** the success case. No session was given a short tracked command to use, so the test shows that long pasted lines stop, not that a good step gets written. A hook that refuses such a step outright is proposed in the report and requested from the dotfiles coordinator; it is not part of this change.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Skill text only. Steps for this machine are written as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
