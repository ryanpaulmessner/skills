## Summary

```text
retire --close → queue closed IDs in .git/dispatch-closed
publish → own tickets and builds + queued ticket files that differ from base
        → clear carried IDs after branch push succeeds
records --list → paths and counts, optionally limited by repeated --folder
```

Both publication paths replace the home prefix with `~` in committed copies. For older closures, review `records --list --folder tickets` before using `records --folder tickets --ticket <id> --title '<title>'`.

## Evidence

- **Before:** scratch publish failed at documents with `unsafe record path: builds/x-2/report.md`. **After:** the branch contains nothing from x-2. A link in x-1 still fails.
- A rejected push retained x-3. Retry carried it once. A matching work-branch copy cleared silently.
- Preview left checkout and bare remote files byte-identical. Tickets-only publication excluded an unsafe build folder. All four folders committed `~` and synced cleanly.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 375 passed. `docket check`: valid, no errors.
- No UI to try. Tests used scratch repositories, not real pull requests.

## Merge Danger

**Door:** two-way

**Blast Radius:** medium

A publish carrying closures holds the queue lock through gates and push. Other closures and publishes can wait; stop requests use a separate lock.

Every coordinator publishes and retires through these scripts. A retire that closes a ticket waits while another publish in the same checkout is carrying closed tickets through its gates (a few minutes); it does not fail.

**Not verified:** a real publish or records run with this code; the first is the next pull request here. If the machine stops between the push being accepted and the list being cleared, a ticket id stays pending and its file rides again unchanged, which is harmless.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
