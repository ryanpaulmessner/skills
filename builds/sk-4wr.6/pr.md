## Summary

The coordinator now claims a ticket when its build starts; the build no longer changes ticket status. This is the "claim: coordinator" row of the split's writer table, and it means a build needs no other session to get going.

```diff
 launch.py start <ticket>            first launch
   hc run … pi …                       start the build
   confirm native startup
+  docket update <id> --status in_progress   for the primary and each --also ticket
+                                            that was unclaimed before the launch
   docket hold <also> --waits-on <ticket>

 brief-template.md
-  Start with `docket update <id> --status in_progress` for each unclaimed ticket
+  The coordinator has claimed the tickets. Do not change ticket status.
```

- A failed startup claims nothing. A fix round claims nothing.
- If a claim fails after a confirmed start, the launch stays recorded, the message names the ticket to claim by hand, and `start` exits 1. It never relaunches.

Read-only audit in the report: every record `closeout.py retire` writes (status, close, holds, notes, steps, questions) is written by the coordinator's own command, with no other session involved.

## Evidence

- **Before:** the brief told the build to run `docket update <id> --status in_progress`, so the claim depended on the build acting on that line.
  **After:** command-line tests with a fake `hc` and `docket` show one claim per unclaimed ticket after a confirmed first launch, none on a failed startup or a resume, and after a failed claim the second `start` refuses with only one `hc run` made.
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 314 tests pass, also under Python 3.9.

**Not verified:** a real launch. The first real build started after merge is the live check: its ticket should read `in_progress` without the build having run the command.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

First launches only. A build started from an old brief would also run the claim itself, which is harmless: the ticket is already `in_progress`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
