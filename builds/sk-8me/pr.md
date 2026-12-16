## Summary

A build launched as "nothing a user sees changes" whose ticket turns out to be visible can now take the owner's design pick with one command. Before, publish refused it and the only way through was editing the launch record by hand. docket-4bo.15 is waiting on this.

```text
launch.py design <ticket> --design 'TICKET QUESTION PROPOSAL OPTION'   (repeat per design ticket)
  no build recorded, or its worktree is gone            → refused
  the build is a design round, or not launched yet      → refused
  value is none / round / anything but the pick form    → refused (a build cannot drop its design)
  same live check as launch: ticket labelled design, question is kind design, answered,
    the owner's pick, approved, proposal id matches     → else refused, record untouched
  then: the loop record's Design lines are replaced, and a
    "Design replaced: <old> at <time>" line is added
  the same pick again                                   → no change
```

Publish itself is unchanged: it still refuses any disagreement between the label, the record and the live pick. `launch.md` gains one rule ("Visible after launch") saying when to use the command and that nobody edits the record by hand.

## Evidence

- **Before:** two new tests failed (`launch.py` had no such command).
  **After:** they pass. The first walks the real case: launch with None, label the ticket, five ways the pick can fail to be the owner's current one (each refused with the record byte-identical), then the approved pick. The record afterwards has exactly one Design line, read with the same pattern publish uses.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 231 tests OK; `python3 scripts/check.py` → 0 errors.

**Not verified:** no single test runs this command and then `closeout.py publish` together; the existing publish test covers a record with such a line. The real run is the docket coordinator's: the command for docket-4bo.15, then publish, recorded on sk-2ig.

## Merge Danger

**Door:** two-way

**Blast Radius:** design gate

This command writes the line the publish gate reads. It runs the full live check before writing, and publish checks the live pick again, so a stale or wrong line cannot publish. The record is rewritten in place in one write; a crash mid-write could leave a damaged `loop.md`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
