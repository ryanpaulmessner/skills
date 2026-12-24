---
id: sk-zss
title: "Merge rules follow project type"
type: epic
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: null
close_reason: null
---

## For you
Each project has a type, and the type sets how its work merges: from "full production" (today's rule: your Approve on the current head before any merge) through "personal" to "prototyping", with room for more types later. You stop approving every pull request in projects where that costs more than it protects, and keep it where it matters.

## Why now
Owner, 2026-12-19: "our merge strategy should follow our different project types, from 'full production' to 'personal' to 'prototyping'", and "we may have others too". Today every repo uses one rule: merge only after the owner's Approve on docket's Pull requests screen.

## Touches
Spec first (tight-spec plus design pack): the merge rule in ~/dev/AGENTS.md, the merge guard hooks (Claude Code and pi), dispatch's publish and integrate stages, the factory (gates per type), docket's Pull requests screen and notices, and where each project's type is stored.

## Leaves alone
Build launching, slots and review; work_mac.

## How to check
Settled by the spec. At minimum: a production project still refuses a merge without Approve at the current head; a project of a lighter type merges by its own rule and tells you it did; an agent can't change a project's type or the guards to skip a rule.

## Risk or cost
High: this loosens the merge guard. The type must live where agents can't edit it, and changes to guards or merge policy must always need Approve.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19 published (sk-q-809b3dae04f211d1): sk-zss.1 (factory table, stage-log head) -> docket-bzn (verdict in docket pull show; blocked by sk-zss.1) -> dot-hfs (merge guard accepts typed verdicts; blocked by docket-bzn) -> sk-zss.2 (dispatch: prototyping skips review, Inbox notice, live trial; blocked by sk-zss.1, docket-bzn, dot-hfs). Owner step to set starting types: filed by the docket coordinator when docket-bzn merges. docket-sux (Pull requests screen shows type; design) blocked by docket-bzn. Cross-repo edges are notes. Spec docs/specs/merge-types.md and pack .design.md, uncommitted, to publish with records.
