---
id: sk-t9u.3
title: "dispatch: close-out is two commands, publish and retire"
type: task
status: closed
priority: 1
parent: sk-t9u
blocked_by: ["sk-t9u.1"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 44. closeout.py verified against temporary Git remotes (22 tests, each failing first) and used live to publish and retire this build after approval and merge."
---

## Incident
Close-out was typed by hand about twenty times on 2026-12-13: merge main into the branch, copy the report, write the body, add records, push, open the pull request; after approval verify the answer, merge, sync main, rerun gates, close tickets, clean previews, remove the terminal and its test terminals, remove the worktree, delete the branch. Slips seen: a ticket left 'in progress' after its build was removed (docket flagged it); preview cleanup order varied; the approval check was done by eye.

## Build
- closeout.py publish <ticket>: merges main and stops on conflict; requires the report and pr.md (pr skill template, Try it rule); reruns the repo gate; pushes the named branch; opens or finds the pull request; prints the one line for the owner. Never files a question.
- closeout.py retire <ticket> --close|--keep: requires the pull request merged and, where the merge-approval rule is on, the recorded accept for that URL; syncs main; closes the ticket with a reason or leaves it open with a hold; preview cleanup; removes the build's finished child terminals, its terminal, worktree and branch; never forces.

## Acceptance
- [ ] Unit tests with fake gh, hc and docket for the refusals (unmerged, wrong pull URL, declined, dirty worktree, live child)
- [ ] dispatch Close out steps 6 to 9 shrink to the two commands plus the judgment steps (review, try-it)
- [ ] One real build closed out with it

## Notes
- 2026-12-13 user: Owner chose the records rule (sk-q-5bc104963b2a51a4): a small records-only pull request at epic close or session handoff; feature pull requests carry only their own report and body. Build it into close-out: publish stops adding coordinator records; a third command opens the records pull request.
