---
id: sk-rsv
title: "Publish refuses when an unrelated ticket has an unsafe record path"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 134 merged: publish carries only its own ticket file and build records plus ticket ids retire queued in .git/dispatch-closed; records gains --list and --folder and scrubs the home folder. 375 tests pass. Reproduced and fixed the unrelated-symlink refusal reported by the docket coordinator."
---

## For you
A publish no longer stops because some other, long-closed ticket has an odd file under `builds/`. The docket coordinator hit this on the first publish with records riding along (2026-12-16): `closeout.py publish docket-zoy` failed with "unsafe record path: builds/docket-ghb/report-2.md", an old untracked symlink.

Cause: to find closed ticket files that should ride along, publish scans every managed record in the checkout (`sync-main.py local_records`) and that scan refuses on any unsafe path anywhere. Publish only ever commits the published tickets own `builds/<ticket>/` files and closed ticket files under `tickets/`; it does not sweep other build folders.

Fix: the closed-ticket lookup reads only `tickets/`; an unsafe path is refused only when it is one of the files this publish would commit. Print how many closed ticket files ride along before committing.

## How to check
A scratch publish with a symlink under another ticket build folder succeeds and commits nothing from that folder. A symlink in the published ticket own folder is still refused.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
- 2026-12-16 user: Narrowing agreed with the docket coordinator (2026-12-16): its checkout has 85 closed ticket files that differ from main, and all would have ridden in one docs pull request. (1) A closed ticket file rides along only if retire recorded it since this feature: retire appends the ticket id to a pending list under the git common dir; the next publish carries exactly those ids, names them, and clears each on a successful push. No scan of tickets/ for closed files. (2) records gets a --list mode that prints every path it would commit and commits nothing, and a --folder option (repeatable: tickets, questions, steps, builds) to limit what it takes. (3) records scrubs the home folder to ~ as publish does.
