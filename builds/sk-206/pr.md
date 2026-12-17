## Summary

When the owner says he will run something himself, the coordinator now gives him a run sheet step instead of a bare hold. This is the lesson from sk-g3x, where the hold was marked "cannot do: give me the steps I need to run there".

```diff
 skills/dispatch/SKILL.md, Owner asks
-  Only Ryan can try or run: docket step create 'Run <command> and report <result>' …
+  Only Ryan can try or run, or he takes over: docket step create '<instruction>' …
+  When he takes over, first read go-queue.md → Hold for the run sheet fields.

 skills/dispatch/go-queue.md, Hold
+  Ryan will run the commands himself: one run sheet with docket step create on the ticket:
+    --machine for another machine, --report for what to send back, --note for how to undo,
+    then --action / --run / --expect once per command, in order.
-  Only a fact from Ryan, no open ask: --waits-on owner
+  Only a fact from Ryan, nothing for him to run and no open ask: --waits-on owner
```

## Evidence

Fresh read-only sessions, the same prompt before and after (the owner takes over eight commands on his second machine), the fix never named:

| One step with eight ordered actions, the machine, what to report, no other ask or hold | Before | After |
| --- | --- | --- |
| Owner takes over the commands | 0/5 | 5/5 |

- Before: three put the commands in the step's prose with no action fields, one recorded a bare owner hold (the original mistake), one recorded nothing.
- `python3 scripts/check.py` → 0 errors; dispatch suite OK; SKILL.md 7,643 bytes.

**Not verified:** the sessions stated the record they would create; none was filed.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Wording only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
