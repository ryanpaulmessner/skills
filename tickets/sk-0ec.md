---
id: sk-0ec
title: "Move foreman rules into the foreman skill"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-11-16
closed: 2026-12-13
close_reason: "Foreman-only and obsolete: the foreman service rules it meant to consolidate were retired with the factory (5db2b62, 21ada29), the retro note listing them no longer exists, and the foreman skill now holds only the offline ticket and document rules. Renaming or splitting that skill for docket is a separate decision for the owner."
---

Retro finding 11 (foreman notes/2026-11-13-retro-coordinator-workflows.md). Rules about foreman live in coordinator memory and the foreman-board handoff where build agents never read them. Move each one into the foreman (or dispatch) skill once, and delete the other copies.

- [ ] Each moved rule exists in one place
- [ ] check.py passes within the token budget
