---
id: sk-0ji
title: "A design pass can be launched for a ticket labelled design before the owner's pick exists"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 90 at head 87cb170: design round (launch without a pick, publish always refused, retire --design-round checks images on pr-assets and keeps the ticket open). 224 tests; fresh sessions 0 of 5 before, 5 of 5 after. A real design round is still to be observed (docket-u7y), tracked on sk-2ig."
---

## For you
Today a ticket labelled design cannot get its mockups built: launch.py start and prepare --self both refuse until an approved pick exists, but the pick needs the mockups. This gives the design pass its own sanctioned path, so the label can go on the ticket from the start.

## Why now
Found in the end-to-end proof (sk-2ig) by docket coordinator t1fx, 2026-12-14: docket-u7y is held on it, and the only way through today is to leave the design label off until the pick, which defeats the label and the new needs_design queue state.

## Touches
- skills/dispatch/scripts/launch.py: a design-round launch for a design-labelled ticket (for example 'prepare --design-round' and a brief Design line 'Design round: mockups only'), allowed without a pick
- skills/dispatch/brief-template.md and launch.md: what a design-round build may do: produce design-pack views and prototype captures, commit images to the pr-assets branch folder for the ticket, report image URLs and proposed option names; it changes no product code that merges
- skills/dispatch/scripts/closeout.py: publish refuses a design-round build (nothing merges); retire closes it out without a pull request and removes its worktree
- skills/to-tickets, design-pack and dispatch SKILL.md: the order is label, design round, kind-design question, pick, build
- Alternative to weigh in the build's first step and report before coding: no new mode, the design pass is its own unlabelled ticket that the labelled ticket is blocked by. Say which is simpler and safer and why.

## Leaves alone
The rule that a build of the change itself needs the owner's pick. Docket (unless the build finds needs_design must tell a design round apart; then report it, do not change docket).

## How to check
- Tests, failing first: a design-labelled ticket with no pick can start a design round; the same ticket's ordinary start is still refused; publish of a design-round build is refused; retire cleans it up with no pull request.
- Fresh sessions: asked to get a design-labelled ticket with no mockups to buildable; count sessions that launch a design round first (target 5 of 5) versus remove the label or write None.
- One real run with docket-u7y, agreed with t1fx.

## Risk or cost
A design-round build that edits product code could smuggle a visible change past the pick: the refusal at publish is the backstop and must not be skippable.

## Visual change
No

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
