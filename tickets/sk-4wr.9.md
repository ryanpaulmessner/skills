---
id: sk-4wr.9
title: "lessons skill tells a build session to file a ticket; builds report lessons to the coordinator instead"
type: chore
status: closed
priority: 2
parent: sk-4wr
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "No change needed: 0 of 5 baseline build sessions said they would file a lesson ticket; all five put the proposal in the report and left filing to the coordinator (builds/sk-4wr.9/report.md)."
---

## For you
A build that is corrected mid-work reports the lesson to its coordinator, which files the ticket. Builds never create tickets, as the brief already says.

## Why now
Found by the sk-4wr.6 writer audit, 2026-12-16: skills/verify-before-claiming/SKILL.md:62 routes corrections to skills/lessons/SKILL.md:38-41, which tells the caller to run the ticket tool to file a lesson and check. It does not distinguish a build session, so it contradicts the brief ("Report discovered work rather than creating tickets here") and the split writer table (lesson from build work: coordinator).

## Touches
One conditional line in skills/lessons/SKILL.md step 7: a build session (it has a brief with a coordinator address) writes the proposal block in its report and sends it to the coordinator; everyone else files as today. Tested per writing-for-agents with a baseline.

## Leaves alone
The rest of the lessons skill; verify-before-claiming.

## How to check
Before and after reps of a build-session prompt that receives a correction: after, none runs the ticket command and each puts the proposal in its report.

## Risk or cost
Small.

## Visual change
No
