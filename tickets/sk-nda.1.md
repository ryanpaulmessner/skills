---
id: sk-nda.1
title: "Remove foreman wording from the skills; name the ticket-tool skill for what it does"
type: task
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 30 (7592fbb); links applied: tickets added and foreman removed in ~/.claude/skills and ~/.agents/skills, and a second dry run shows 0 actions. Two fresh sessions picked docket or the foreman fallback correctly from the skill alone. Left: FOREMAN_SESSION (sk-nda.3); five AGENTS.md files in other repos still name the old skill (list in builds/sk-nda.1/report.md), passed to their owners."
---

## Context
18 skills mention foreman (2026-12-13: foreman 7, dispatch 6, to-tickets 4, finishing-a-development-branch 3, wayfinder 2, lessons 2, flow 2, code-review 2, and one each in triage, tight-spec, skills-sync, research, pr, orient, implement, handoff, devserve, design-pack). Most are 'select $TICKETS per the foreman skill'. Foreman's factory is parked; four repos use docket; others with tickets/ keep foreman's offline verbs until cutover.

## Decision for the owner (ask before building)
Rename the `foreman` skill to a name for its job (coordinator's recommendation: `tickets`) and keep the foreman fallback inside it, or keep the name until the last repo cuts over. A rename touches catalog.toml, every referring skill, AGENTS.md's Tickets block here and in other repos, and the env variable FOREMAN_SESSION used by devserve and dispatch (decide whether that is renamed too; it is an interface other repos' briefs use).

## What to build
- The ticket-tool skill leads with docket; the foreman fallback is one short section.
- Every other skill refers to it by its (possibly new) name; no skill tells an agent to use a foreman service or board.
- The docket-only abilities the skill never mentions are covered or pointed to: questions, go marks, capacity, stages (`docket --skill` is the reference; do not restate it).

## Acceptance
- [ ] `rg -il foreman skills` lists only the fallback section (and FOREMAN_SESSION if kept, with the reason written down)
- [ ] scripts/check.py passes within the always-on budget; scripts/link.py --apply leaves no dangling link for an old name
- [ ] A fresh session in a docket repo and one in a foreman-ticket repo each pick the right tool from the skill alone (tested with fresh sessions)
- [ ] AGENTS.md here and ~/dev/AGENTS.md point at the right skill name (the second through its owner)

## Notes
- 2026-12-13 user: Owner (sk-q-ef8118ccd17f23e0): rename the skill to 'tickets'; keep FOREMAN_SESSION (its rename is sk-nda.3).
