---
id: sk-uxi
title: "Build brief: change files with the edit or write tool, not shell heredocs or cat >>"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 232: builder worker standing rules tell builds to write files with the edit or write tool."
stage: "end"
---

## For you
Builds stop getting blocked on ordinary file writes.

## Why now
Lesson, 2026-12-19. sk-i4k.5 appended a section to research/skillopt.md with 'cd … && cat >> file <<EOF'. The guard refused: 'Owner action or unclear target: ask the owner through a docket question.' The refusal named no accepted form, so the build stopped and asked. The coordinator hits the same rule: heredoc writes in compound commands are refused because the guard can't tell where they write.

## Touches
- skills/dispatch/brief-template.md: one line saying to create and change files with the edit or write tool, and never with heredocs, cat >>, tee or sed -i in a compound command, because the guard refuses writes it can't place.
- The brief-rendering test.

## Leaves alone
The guards. A clearer refusal that names the accepted form is dotfiles' to decide (docket-owner.py's message).

## How to check
The rendered brief has the line, and the dispatch suites pass on both Pythons.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
