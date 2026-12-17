---
id: sk-t9u.4
title: "dispatch: split the skill so the part in use stays loaded"
type: task
status: closed
priority: 2
parent: sk-t9u
blocked_by: ["sk-t9u.3"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 45. SKILL.md 20,482 to 9,736 bytes with four phase files; fresh sessions 0/5 to 5/5 naming the phase file; every old line mapped in the report. First build launched by launch.py and closed out by closeout.py: the Tickets/Ticket field mismatch found at publish was fixed with a test that uses launch.py to write the loop record."
---

## Incident
The dispatch skill is long enough that after a context summary the session keeps only a cut-off copy and must reload it; on 2026-12-13 the coordinator acted from the cut copy several times. The repo's own rule is that long reference material goes in files a skill loads on demand.

## Build
Keep SKILL.md to the state machine, the rules that bind every turn (Go queue, Owner asks, never push main, never a question for a pull request) and pointers. Move Prepare and brief, Launch, Billing and fallback, Close out and Recovery to files loaded when that phase starts. Once the launch and close-out commands exist, much of that text is replaced by them.

## Acceptance
- [ ] SKILL.md under an agreed size (measure today's and propose one)
- [ ] Fresh-session check: a coordinator given only SKILL.md and a ready line loads the right phase file before acting, 5 of 5
- [ ] No rule lost: rule sentences before and after compared in the report; check.py passes

## Notes
- 2026-12-13 user: Dependency on sk-t9u.2 removed by the coordinator: its code is merged (pull requests 42, 43); sk-t9u.2 stays open only until this ticket's build is launched with launch.py.
