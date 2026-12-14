---
id: sk-s40
title: "Skills: ticket files only, drop the beads fallback"
type: task
status: closed
priority: 2
parent: null
blocked_by: ["sk-ly4"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-11-22
closed: 2026-11-22
close_reason: "57cd060 on main; ready-repos scan exits 0 with no bd calls; retained beads lines are the adopt note and legacy flag names"
---

User decision 2026-11-21: no beads anywhere. Remove the beads branch from dispatch, foreman, orient, to-tickets (references/beads.md), triage, implement, lessons, flow, wayfinder, code-review, skills-sync (--file-beads becomes ticket files), ready-repos.py and its tests, and pi-window's wording. Keep pi-window's --bead flag working as an alias if the board still records it. A repo with no tickets/ is reported as untracked, pointing at foreman adopt.

## Acceptance
- [ ] rg -i 'beads|\bbd ' skills scripts shows only adopt's one-way conversion note and the --bead alias
- [ ] ready-repos.py ignores .beads directories; its tests pass
- [ ] scripts/check.py passes
