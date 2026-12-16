---
id: sk-edu
title: "Every ticket the skills file carries docket's six approval parts (before docket-yvy is installed)"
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
close_reason: "Merged in pull request 89 at head 21c704b: tickets skill owns docket's approval parts; six skills point to it; sync.py and the close-out fixture file complete bodies. 217 tests; docket's 180 build accepted the new bodies in a scratch store; fresh sessions 5 of 5 after tightening."
---

## For you
After docket pull request 180 (docket-yvy) is installed, 'docket new', 'update' and 'reopen' refuse a ticket without the approval parts, for every type in every docket repo. This makes every skill, script and test here that files or edits a docket ticket produce those parts, so coordinators and builds are not refused.

## Why now
Docket coordinator t1fx, 2026-12-14: pull request https://github.com/rpmessner/docket/pull/180 is open and not merged. Once installed, the unchanged skills cannot file tickets (lessons, to-tickets, sync reports, orient extras), and the close-out test suite fails where it runs the real docket.

## Touches
- skills/tickets/SKILL.md (Ticket tool): the rule and headings, text proposed in /home/rpmessner/dev/utils/docket/builds/docket-yvy/report.md under 'External callers to route'
- skills/dispatch/SKILL.md line 63 (Next Go) pointing at it, within the 9,800-byte cap
- Every other place that files or edits a docket ticket: skills/to-tickets, lessons, orient, skills-sync, wayfinder SKILL.md; scripts/sync.py --file-tickets and scripts/test_sync.py; skills/dispatch/scripts/test_closeout.py near line 385 (runs the real 'docket new' in a scratch repo)
- Parts, in order, before Notes: ## For you, ## Why now, ## Touches, ## Leaves alone, ## How to check, ## Risk or cost, ## Visual change (Yes or No; Yes requires the design label)

## Leaves alone
Foreman repos and their ticket verbs. Docket itself. Existing tickets (docket's migration is docket's business).

## How to check
- With the docket build from pull request 180 on PATH in a scratch store: 'docket new' with a body produced by each changed caller is accepted; the old body is refused (seen once, as the red).
- scripts/sync.py --file-tickets files a ticket that docket accepts; unittest discover for skills/dispatch/scripts and scripts/ pass against both the installed docket and the new one.
- Fresh sessions (5 before, 5 after): asked to file a small chore from the tickets skill; count bodies with all parts in order and a correct Visual change answer.
- python3 scripts/check.py; dispatch SKILL.md byte count stated.

## Risk or cost
Must merge before docket installs pull request 180, or ticket filing from the skills stops working everywhere. Merged early it is harmless: today's docket accepts the longer body.

## Visual change
No

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: t1fx 2026-12-14: will not install any docket build containing pull request 180 until skills says sk-edu is merged (if the owner approves 180 first it merges but installs are held, which holds back everything after it; tell t1fx at once when sk-edu lands). Test binary of the 180 build (head 3e664d9): /tmp/claude-1000/s/154433767668/scratchpad/docket-180; use only with a scratch store and a temporary HOME/XDG.
