---
id: sk-eqk
title: "analyze-sessions: run the weekly intervention report on a schedule"
type: task
status: closed
priority: 3
parent: sk-2f2
blocked_by: []
related: ["sk-81s.8"]
supersedes: []
discovered_from: null
labels: []
created: 2026-10-19
closed: 2026-12-13
close_reason: "Merged in pull request 28. Weekly upkeep asks once whether to run the intervention report and where to save it; no schedule (owner's choice, sk-q-b67890e4ba1e6554). The report itself was not run."
---

## Context
`skills/analyze-sessions` (built 2026-10-05) has a weekly intervention-report workflow: extract, `stats`, `interventions`, group by cause, propose one fix per repeated cause, write `~/dev/work/notes/interventions/<date>.md`. It ran once (2026-10-05); nothing triggers it. Its cache (`~/.cache/analyze-sessions/messages.jsonl`) only keeps messages if `extract` runs before Claude Code deletes transcripts (30 days; see the dotfiles cleanupPeriodDays ticket).

## What to do
Run `extract` plus the report weekly (report-only, like sk-81s.8), and remind Ryan when a report is ready. Never apply fixes automatically.

## Notes
- 2026-12-13 user: Owner (sk-q-b67890e4ba1e6554): on request: a step in the weekly skills upkeep asks whether to run it; the report goes where he says at run time. No schedule.
