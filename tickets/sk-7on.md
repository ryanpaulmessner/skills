---
id: sk-7on
title: "preview-cleanup reports failure when devserve ls runs during an async drop"
type: task
status: closed
priority: 3
parent: sk-9ro
blocked_by: ["sk-9ro.5"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-10-20
closed: 2026-12-13
close_reason: "Last line shown 2026-12-13: preview-cleanup.py try-it-sk-9ro.5 passed on its first run against a real We Go Next preview with a database (unit removed; 0 units and 0 preview databases after). The original failure was never reproduced (1,222 concurrent reads succeeded); pull request 13 added diagnostics that would name the cause if it recurs."
---

## What happened
2026-10-20, closing out fm-doclinks and fm-docpanel: `preview-cleanup.py <name>` printed "Preview cleanup failed; keep the session window: devserve ls --json returned non-zero exit status 1" for both. The journal shows both previews were stopped and their `-cleanup` (`_drop`) units started at that moment, so `down --drop-db` succeeded and the re-list failed. A retry a minute later listed nothing and passed. First seen right after the cross-platform devserve merge (sk-99j); unknown whether it predates it.

## What to build
Reproduce: `devserve ls --json` while a preview's async drop holds the devserve lock. `ls` should wait for or not need the lock, or preview-cleanup should retry the re-list briefly. Capture ls's stderr in the cleanup failure message.

## Acceptance
- [ ] A test reproduces ls failing during a drop (or proves another cause) before the fix.
- [ ] preview-cleanup passes on the first run for a preview with a database.

## Notes
- 2026-12-13 user: Diagnostics merged (pull request 13); no race reproduced (1,222 concurrent reads succeeded). Left open for one line: preview-cleanup passes on the first run for a real preview with a database. That can be shown at the close-out of sk-9ro.3's build, once an app is registered (sk-9ro.5).
