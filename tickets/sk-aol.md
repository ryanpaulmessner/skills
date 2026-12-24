---
id: sk-aol
title: "Dispatch accepts a ticket whose look the owner specified, with no mockup round"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 133 merged: launch.py accepts Specified for a ticket docket reports as visual specified and copies the owner quote into the brief; publish requires Visual change lines and a manifest row per specified ticket, no pick. 369 tests pass. Queue pickup for an approved specified ticket is asserted by docket own test, first seen for real on the first such ticket."
---

## For you
A ticket that answers "Specified" under Visual change, with your own words quoted, builds without a mockup round. The build gets your words in its brief, and the pull request still shows before and after pictures.

You approved this as part of docket-q-b7a29bbe65677737 (2026-12-16); docket-79v.1 is merged, so `docket show --json` now gives `visual` and `visual_quote`.

- `launch.py`: a third Design line, exactly "Specified: the owner described the look", followed by the quote copied from `visual_quote`; refused unless the ticket says specified.
- `closeout.py publish`: for such a build, require the Visual change lines and the before and after table (evidence manifest), and no question, proposal hash or option.
- The design rule text in `launch.md` and `closeout.md`.

## How to check
A scratch ticket with "Specified" and a quote launches with the quote in its brief and no design question; its publish refuses without pictures and passes with them. A ticket with the design label still needs a mockup round and a pick.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
