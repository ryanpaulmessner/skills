---
id: sk-lr1
title: "A parked repo gets no notices, merges or 'no coordinator' messages from the global coordinator; orient lists it as parked"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 73: global coordinator skips parked projects silently, launch refuses with the parked message, orient lists them on one Parked line. 190 tests; fresh sessions 5 of 5 silent and 5 of 5 list as Parked. Live check follows docket-mko's install."
---

## Source
2026-12-14, owner: wants a 'parked' state on an entire project until he is ready to work on it again. Docket's half is docket-mko (Backlog, needs his Go). Planned shape from docket's coordinator (t1fx), NOT built yet, do not encode until t1fx confirms it is merged and installed: in 'docket coordinator --json' a parked repo's entry is {"source":"parked"} with no address and no global_address; excluded from 'docket stalled', capacity next and ready/question notices; hidden from the window's top bar, listed under a Parked group. Only the owner parks or brings back.

## Build (after docket-mko is installed)
- skills/dispatch/global.md: source 'parked' → do nothing for the repo: no notice passed on, no merge, no message to the owner.
- skills/orient/SKILL.md: list parked repos as parked, not as unknown or failed.
- Coordinators never park or bring back a repo.

## Acceptance
- [ ] Fresh sessions before and after: the global coordinator given a notice and an approved pull request for a parked repo does nothing and says nothing
- [ ] check.py within budget

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: t1fx 2026-12-14: docket-mko is built (pull request coming, not installed). Final JSON: 'coordinator --json' gives a parked checkout exactly {"source":"parked"} (no address, no global_address: skip it, no fallback, no warning); 'stalled --json' for a parked repo is {"tickets":[],"skipped":[]}; 'capacity --json' has status "parked" with next [] (never dispatch there even with free slots; running/ids keep their meaning). Owner commands: docket park --owner / unpark --owner; agents never run them. Parked state lives in the user config. Full text: /home/rpmessner/dev/utils/docket/builds/docket-mko/report.md
