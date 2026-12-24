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

**Blast Radius:** records

A publish carrying closures holds the queue lock through gates and push. Other closures and publishes can wait; stop requests use a separate lock.

## Review notes

- Standards: no open findings against 69dab4c9. Changes stay in dispatch scripts, CLI tests and closeout step 9.
- Spec: no open findings. Checked all three commits: 7482de1, 1fa7482, 895634e.
- Risk: a scratch pre-receive hook confirmed a competing lock was denied with x-3 still pending. After push the lock was available and the queue empty. A crash between remote acceptance and local clearing could leave an ID pending. No live forge or Python 3.9 run per brief.
- No scratch terminals started.
