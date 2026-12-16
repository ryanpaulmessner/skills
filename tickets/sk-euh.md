---
id: sk-euh
title: "Leftovers from the ticket approval parts change: stale example in to-tickets references and a pointer in triage"
type: chore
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
close_reason: "Merged in pull request 92 at head 2534064: briefs authorize their own read-only test sessions (sk-jmo); to-tickets reference and triage point at docket's approval parts (sk-euh). 224 tests. Wording not tested with fresh sessions; the next build needing test sessions is the first evidence."
---

## For you
Two remaining places that describe ticket bodies agree with docket's required approval parts.

## Why now
Left out of sk-edu on purpose and named in its report: skills/to-tickets/references/files.md line 12 still shows a raw spec as ticket input, and skills/triage/SKILL.md line 69 edits ticket bodies with no pointer to the parts. Docket's pull request 180 is being installed, after which a body copied from either is refused.

## Touches
skills/to-tickets/references/files.md, skills/triage/SKILL.md: a docket-only clause pointing at the tickets skill's 'Docket approval parts'.

## Leaves alone
Foreman wording in both files. Adopted upstream text beyond the one clause (check catalog.toml mode first; if a file is adopted byte-identical, record the decision instead of editing).

## How to check
python3 scripts/check.py passes; a body written by following each file is accepted by the installed docket in a scratch store.

## Risk or cost
Editing an adopted file breaks its byte-identical rule; check the mode first.

## Visual change
No

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
