---
id: sk-nda
title: "Docket alignment: the skills speak docket and Herdr, not foreman"
type: epic
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-14
close_reason: "All 22 children closed. The skills, hooks and scripts speak docket and Herdr: launch.py, closeout.py, sync-main.py, go-state.py, coordinator-start (start, focus, resume), owner steps, sent-back notices. README reviewed at close: one sentence added for coordinator-start (pull request 61); the rest already matched."
---

## Goal
A fresh coordinator or build session, given only the house skills, works a docket repo correctly: it finds tickets, questions, go marks and wake-ups without foreman-era wording or a handoff note. Direction: Herdr runs, docket records; glue between them lives in these skills.

## In scope
- Skill text that still says foreman (18 skills on 2026-12-13), including the name of the `foreman` skill.
- Starting a coordinator, and what each docket wake-up line means.
- Removing skills-side stopgaps once docket covers the case itself.

## Out of scope
Repos not yet cut over keep working: the offline foreman ticket verbs stay documented until the last one moves.

## Done when
Every child is closed, `rg -il foreman skills` lists only the fallback for repos not cut over, and the README is reviewed for what a reader now needs to know.
