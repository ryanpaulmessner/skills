---
id: sk-xr6
title: "Spec: Open Factory Spec drives the work (phase 1)"
type: epic
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: null
close_reason: null
---

## For you
Spec for making an Open Factory Spec (OFS 0.2.0) factory drive the work, as first asked on 2026-12-13. Phase 1: one shared factory in skills, which the coordinators follow as foreman, with every stage change logged in docket's build records. Draft: docs/specs/factory.md (uncommitted in the main checkout). Two questions are open (Q8 model source, Q9 side paths); see the docket question on this ticket. No build tickets until you approve the spec.

## Why now
The 2026-12-13 blueprint drifted into a file nothing reads, and switching builds to agy by hand cost 14 relaunches.

## Touches
The dispatch skill, launch.py model selection, the loop record, and a new shared factory folder.

## Leaves alone
Docket's code and ticket format, Herdr, chat sessions, and the coordinator name.

## How to check
You approve the spec; build tickets are filed from it, ending with a phase-2 spec ticket blocked by all of phase 1.

## Risk or cost
Changes where model defaults live (host file to factory). Product decision.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-18 user: From sk-xr6.4's build (2026-12-18), for phase 1 follow-up: (1) The factory has no edge for a try-it problem found before a PR exists while the build is still in review. The scripts log review and try-it lazily, at round or publish, so today this shows as review → correct. Decide whether try-it should be logged when a preview starts. (2) skills/flow, skills/tickets and skills/finishing-a-development-branch still say 'Close out step 6' in prose about gates. The links still resolve. (3) Docket: 'docket doc show loop' lists Stage log lines as unknown (routed to the docket coordinator).
- 2026-12-19 user: sk-xr6.5 drafts routed 2026-12-19: docket (t2j6) and dotfiles (t2j8). form-engine is parked; its draft stays at builds/sk-xr6.5/evidence/form-engine-factory.yaml (also: its AGENTS.md still names the retired foreman skill) until Ryan brings it back.
- 2026-12-19 user: dotfiles adoption filed as dot-jhv (Backlog). It will drop ci:fmt:check as a separate gate (ci:run runs it) and narrow the integrate note: hook script edits are live at merge, and only agents/claude-hooks.json changes need claude:hooks, doctor and a restart.
- 2026-12-19 user: docket adoption filed as docket-k89 (Backlog). Corrections to the sk-xr6.5 draft from docket's coordinator: Mac checks are per-step checks at the exact head asked of the work_mac docket session, not the hosted macos.yml; docket already launches through launch.py; 'no stage key' covers ticket files only, so there's no clash with factory stage labels; the integrate note will say 'the owner' instead of a pronoun.
- 2026-12-19 user: Phase-1 bar (spec decision 6) met 2026-12-19: 11 clean factory builds, 9/9 stages allowed and ending at end: sk-3yv, sk-em2, sk-m5k, sk-i4k.1, sk-d4n, sk-xr6.8, sk-i4k.2, sk-sij, sk-xr6.9, sk-xr6.5, sk-i4k.3. Self builds (sk-xr6.6, sk-xr6.11) not counted. sk-xr6.10 (Finding C) is still open.
- 2026-12-19 user: dotfiles adopted its repo factory file: dot-jhv, dotfiles PR 119 (b35fadf). Checked from skills: repo_factory.py --require ~/dev/dotfiles passes. Remaining: docket (docket-k89); form-engine is parked.
- 2026-12-19 user: All 12 children are closed, but the epic stays open: phase 2 (the runner) follows from the spec merged in PR 234. Its tickets live in the foreman repo once it's onboarded to docket (decision 39), with that epic linked from here. Next: owner approves foreman's docket onboarding in its main checkout; sk-k6c; then to-tickets.
