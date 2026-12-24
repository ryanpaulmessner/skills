---
id: sk-0zu
title: "Design rounds write design-pack.md where publish accepts it"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-18
close_reason: "Merged in PR 173: design-round packs go under builds/<ticket>/evidence/, and publish hints the move for a stray pack."
kind: break_fix
---

## For you
A design round's views land where `closeout.py publish` accepts them, so the real build's publish no longer fails at the documents step and nobody has to move the file by hand.

## Why now
docket's coordinator (t2j6), 2026-12-17: 7 docket builds failed `closeout.py publish` at the documents step with `builds/<ticket>/design-pack.md: not a document layout path; docket doc path <kind>`. Each pack was moved by hand to `builds/<ticket>/evidence/design-pack.md`, which publish accepts. The cause is in skills. `skills/dispatch/brief-template.md` line 16 tells a design round to "produce only `design-pack` views under {repo}/builds/{ticket}/", and publish only carries docket document-layout paths and `builds/<ticket>/evidence/`.

## Touches
- `skills/dispatch/brief-template.md` line 16: write the views to `{repo}/builds/{ticket}/evidence/design-pack.md` (or a named file in that folder).
- `skills/design-pack/SKILL.md`, if it names an output path, and `skills/dispatch/closeout.md` step 3, if it refers to the pack's location.
- Optional: a `closeout.py publish` refusal that names the fix ("move it under evidence/") for a stray `design-pack.md`.
- A test that a prepared design-round brief names the evidence path.

## Leaves alone
Docket's document kinds. The `.pi/design/` PNGs and `pr-assets` flow.

## How to check
`test_launch.py`: a design-round brief tells the build to write under `builds/<ticket>/evidence/`. `test_closeout.py`: publish accepts `builds/<ticket>/evidence/design-pack.md`.

## Risk or cost
Low. One template line, plus tests.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 user: Coordinator review of e0246b8: Standards and Spec pass for the code slice (closeout.py hint plus two publish tests). The template and design-pack edits are held with the live sessions per sk-q-2a860a5fd298f16d.
