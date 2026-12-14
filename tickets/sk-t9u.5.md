---
id: sk-t9u.5
title: "Coordinator sat idle with an empty board and only reported waiting -> when nothing is buildable, file the loop's friction as tickets and recommend the next slice"
type: chore
status: closed
priority: 1
parent: sk-t9u
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 40. go-state.py reports board empty/work (tests failed first, 36 dispatch script tests pass on main); fresh sessions went from 0/5 to 5/5 filing missed work and naming a first pick. Dry runs, one scenario."
---

## Incident (2026-12-13)
For about two hours every reply from this repo's coordinator ended 'nothing is building; waiting on you'. The owner: 'so still nothing's building? what's the problem here, you're the skills harness coordinator and you're not working at all?' Every open ticket was built and waiting on an approval; the board held no other work. The coordinator had a day of friction in its own loop that it had not turned into tickets.

What made the wrong move look right: orient and dispatch say what to do with ready, approved work and never to launch without Go; they say nothing about an empty board, so 'report and wait' looked complete. The AGENTS.md line (friction in the coordinator's loop is a defect to file here) was applied only when the owner corrected something.

## Proposal
check: go-state.py reports 'board empty' (no open ticket that is unapproved and buildable, and every approved one held, waiting or building) as a named state with its own exit code, so the wake-up read says it instead of printing nothing.
blocks: a wake-up in that state answered with only a status line
passes: the same wake-up answered with tickets filed (friction; 'Not verified' and remaining-work lines from the day's reports) and one recommended next slice for Go

## Skill text
dispatch Go queue, one sentence: when nothing is buildable and nothing is unclaimed, do not only report waiting: file your own repeated manual steps and the reports' open lines as tickets, and say which you recommend approving first. Filing needs no Go; launching does.

## Acceptance
- [ ] The state is reported by the script, with a test
- [ ] dispatch and orient state the rule once
Build state: filed; first application done by hand (the tickets of epic sk-t9u)
