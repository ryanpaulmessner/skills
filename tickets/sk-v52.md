---
id: sk-v52
title: "Finished epics go unnoticed -> close-out proposes the epic close and go-state.py lists finished_epics"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 68: go-state.py lists finished_epics and counts them as work; retire prints finished_epic for the last child; closeout.md step 7 tells the coordinator to close the epic or file the rest that turn. 175 tests pass on the merged branch; fresh sessions 5 of 5 act."
---

Owner (via docket coordinator t1fx, 2026-12-14): epic docket-dnc.37 sat open after all 28 children were finished and nothing flagged it; he asked why it does not show as complete and whether process allowed it. Docket half: docket-b1a (check warning plus a Finished state in the window).

check: better API + repo test, skills/dispatch/scripts/go-state.py and closeout.py
blocks: an open epic whose children are all closed, with go-state.py printing an empty board and retire saying nothing about the parent
passes: an open epic with one open child (not listed); a ticket with no parent (retire prints nothing extra)

Scope:
- go-state.py prints finished_epics: open epics with at least one child and zero open children. Always emitted (empty list when none). A non-empty list makes the board work, not empty, so the empty-board sweep sees it.
- closeout.py retire: when the closed ticket's parent now has no open children, print one line naming the epic.
- closeout.md / SKILL.md: on that line or a finished_epics entry, this turn either close the epic (README per the house rule, records PR) or file the remaining work as a child. One sentence; SKILL.md is at its byte cap.
- Fresh-session test, 5 before / 5 after, with the wording kept clear of the test scenario.

build state: filed

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
