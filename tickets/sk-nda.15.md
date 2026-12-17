---
id: sk-nda.15
title: "launch.py: fill the brief's blanks from one file, so a brief is one written file plus one command"
type: task
status: closed
priority: 3
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 53. Live: the brief for sk-nda.16 was filled with 'launch.py fill sk-nda.16 --from <file>' (seven sections, one command, no blanks left) and 'start' then launched t18t."
---

## Incident
2026-12-14: the guard refuses an inline script whose write destination it cannot see, which is how the coordinator had been filling the brief's <<FILL: …>> blanks. The accepted form (the file tool) took seven separate edits per brief.

## Build
'launch.py fill <ticket> --from <file>': the file has one '## <blank name>' section per blank; every blank must be supplied and no unknown section given; refuses otherwise with the names. start's existing check for leftover blanks stays. launch.md says so.

## Acceptance
- [ ] Tests: all blanks filled; a missing one and an unknown one refuse and change nothing
- [ ] One real brief filled with it
