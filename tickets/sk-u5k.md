---
id: sk-u5k
title: "Copy the foreman fork's factory spec, design pack and Herdr comparison into skills"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 228: the foreman fork's factory spec, design pack and Herdr comparison copied to docs/specs/foreman-fork/ from daf21da, scrubbed for the public repo (private repo name and link, paths, owner's name, work IDs). TLA+ model files were never committed in the fork."
stage: "end"
---

## For you
The foreman fork's factory spec, its design pack (with a TLA+ check of the stage machine) and its Herdr comparison are copied into skills, with work names removed, so they survive when foreman's main is reused for the runner. They become inputs to the phase-2 spec (sk-xr6.7).

## Why now
Owner picked this from the foreman survey (sk-q-7e3bedf127a31a55, item 8). These exist only in the fork on the second GitHub account; the planned legacy branch (288293a) doesn't have them.

## Touches
A new folder of reference documents in skills (for example docs/specs/foreman-fork/), from the fork's docs/specs/open-factory-spec.md, its design pack and notes/2026-12-02-research-herdr-comparison.md.

## Leaves alone
The fork itself; skills' own factory spec.

## How to check
The documents are in skills, each with its source commit noted; a search for work project names, IDs, hosts and user paths finds nothing (the spec names a work repo three times, now generic). sk-xr6.7 links them.

## Risk or cost
Small; scrub carefully, since skills is public.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
