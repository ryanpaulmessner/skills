---
id: sk-dlo
title: "Build names follow one pattern across projects"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR #286: new builds are named <ticket id>-<slug> (the id keeps its dot), refused early with the pattern and a ticket example; running builds and explicit --worktree paths keep their names."
stage: "end"
---

## For you
Every build space in Herdr is named the same way in every project, so you can tell the project and ticket from the sidebar.

## Why now
On 2026-12-20 the live build spaces used three styles: free nicknames with no ticket (prfitted, counted), ticket ids with a different hidden nickname (docket-663 shown, mac663 as the id), and short id plus slug with no project (xr6-22-reuse-receipt). The owner called the naming wildly inconsistent between projects and asked for a consistent scheme.

## Touches
How dispatch launch.py prepare accepts or derives the build name, which becomes the worktree folder, the terminal name and the herdr.space label. The dispatch skill text that tells coordinators how to name a build. Possibly the title of the build tab, which is 1 today.

## Leaves alone
Builds that are already running, and the coordinator and chat tab names in project spaces.

## How to check
Prepare a build in two projects with the agreed pattern and see both spaces named by it. A name that does not fit the pattern is refused with a message that states the pattern.

## Risk or cost
Small. The pattern itself is an open owner decision, asked as a question on this ticket; do not build before it is answered.

## Visual change
No

## Notes
- 2026-12-20 docket: Backlog: Deferred by request
- 2026-12-20 user: Owner answered sk-q-db44bdb71e7af25f on 2026-12-20: enforce ticket id plus slug for new builds, e.g. docket-xg4.29-footer, sk-xr6.22-reuse-receipt. Running builds keep their names.
- 2026-12-20 user: 2026-12-20 coordinator: launch.py prepare refuses names that aren't kebab-case, so 'sk-xr6.32-hc-contract' fails with 'expected a kebab-case build name'. Ticket ids contain dots (sk-xr6.32, docket-xg4.29), so the owner's <ticket id>-<slug> pattern needs the name check to allow the id's dot, or a stated mapping (for example dot to hyphen) shown in the refusal message.
