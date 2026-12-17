## Summary

A parked build whose record was written before launches recorded a Design line can start another round. Today all seven parked docket-lqi builds are refused at start.

```diff
 launch.py start, for a round
   the brief's design is compared with the record's "- Design:" lines
-  record has no Design line  →  "Design: round must match loop.md"
+  record has no Design line, brief says None   →  starts; writes "- Design: None: …"
+  record has no Design line, approved pick     →  starts; recorded as replacing "no line recorded"
+  record has no Design line, unapproved pick   →  refused, record untouched (as for any round)
   record has a Design line                     →  unchanged
```

Written by the coordinator, not a build: the change is nine lines.

## Evidence

- **Before:** the docket coordinator's real `launch.py start docket-lqi.3` refused with `Design: round must match loop.md; the owner must pick a pictured option on the design question`. Two new tests reproduced that message.
  **After:** both pass: the None round starts and the record gains exactly one Design line; the unapproved pick leaves the record byte-identical, the approved one is recorded.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 260 tests OK under the current Python and under 3.9; `scripts/check.py` 0 errors.

**Not verified:** the real start. The docket coordinator runs it for docket-lqi.3 after merge.

## Merge Danger

**Door:** two-way

**Blast Radius:** launcher

An old build that did change what a user sees could start a round as None; publish still checks the pull request body's visual-change lines.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
