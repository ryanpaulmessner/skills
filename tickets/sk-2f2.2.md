---
id: sk-2f2.2
title: "devserve up from a worktree root resolves the registered app subfolder, and says which setup step failed"
type: bug
status: closed
priority: 2
parent: sk-2f2
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-14
close_reason: "Merged in pull request 57. Real cold start 2026-12-14 by the coordinator: 'devserve up' from the We Go Next worktree root wgn-tlaci (no preview running) printed http://127.0.0.1:4120; the unit's working directory was the app folder wgn-tlaci/we_go_next, the page answered HTTP 200, and the preview and its database were removed afterwards. Already-running case confirmed earlier by the We Go Next coordinator. The step-named failure message is covered by tests only."
---

## Incident
2026-12-14, reported by the We Go Next coordinator (t17q): a build ran 'devserve up' from a worktree root whose app is registered at a subfolder (we_go_next_dev/we_go_next). devserve used the root as WorkingDirectory, so migrate failed with only 'preview setup failed; check commands and database access'. It cost three round trips.

## Build
- Resolve the registered app's subpath inside the worktree (the registry path relative to its repo root); refuse with a line naming the expected folder when the current folder matches no registered app.
- On setup failure say which step failed (create database, migrate, seed, start) and show that step's output with credentials removed.
- dispatch brief-template.md, the browser-check line: say to run from the app folder (or drop it if the first point makes it unnecessary).

## Acceptance
- [ ] Tests, failing first: up from a worktree root of an app registered at a subfolder uses the subfolder; a folder with no match refuses naming the registered paths; each failing step is named; no DATABASE_URL or password in the output
- [ ] The We Go Next coordinator's next build starts a preview from the worktree root

## Notes
- 2026-12-13 user: We Go Next coordinator (t17q), 2026-12-14: 'devserve up' from a worktree root while that worktree's preview (started from the app folder) was running returned the same URL (port 4122) and created no second unit. Not yet seen for real: a cold start from the root, and a step-named failure. Close on the cold start.
