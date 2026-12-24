---
id: sk-r1n
title: "Publish carries a new epic and its spec with the first child"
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
close_reason: "PR 142 merged: publish carries missing ancestor ticket files and named specs under docs/specs with the first child; records gains --folder docs. 406 tests pass."
---

## For you
The first change under a new epic publishes without a separate records pull request. Reported by the docket coordinator on 2026-12-17: `closeout.py publish docket-8i6.1` failed at the documents commit with "missing parent: docket-8i6", because the new epic's ticket file had never reached the base. It worked around it with `records --folder tickets` (docket pull request 275).

- Publish also carries the ticket file of every ancestor of the published tickets that is missing from the target, named in its output like the closed tickets it carries.
- The spec a change builds from: tight-spec writes `docs/specs/<slug>.md` and `<slug>.design.md`, and nothing carries them to the base (records takes only tickets, questions, steps and builds). Publish carries a spec document that is missing from the target when the published ticket or its epic names that path, and records gains `docs` for the same files. If docket's own check refuses `docs/specs` as a layout path in some repo, say so and carry nothing.

## How to check
In a scratch repo: a new epic with one child, neither on the base; publishing the child carries both ticket files and passes docket's check. A spec named in the epic is carried once, and a second child's publish does not carry it again.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
