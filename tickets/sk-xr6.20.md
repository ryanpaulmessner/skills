---
id: sk-xr6.20
title: "Design-round retire runs before the design question exists, so docket re-grants a slot"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #267"
stage: "end"
---

## For you
A design round's ticket always has an open design question before its build is removed, so docket doesn't hand it another design slot.

## Why now
2026-12-19, docket coordinator: on docket-xg4.35 at 19:29, 'closeout.py retire T --design-round' ran before 'docket question new --kind design', as closeout.md step 3 orders it. That left the ticket Go with no build and no open question. Docket re-granted it a design slot, and the stalled hook flagged it.

## Touches
skills/dispatch/closeout.md step 3: file the pictured design question first (it needs only the pr-assets image pins, which already exist), then retire. closeout.py retire --design-round: refuse unless each ticket has an open --kind design question, unless --discard-design-branch is given (abandon), plus a test.

## Leaves alone
Docket's slot granting; the real build's design → build step.

## How to check
CLI test: retire --design-round with no open design question refuses and removes nothing. With one, it retires as today. With --discard-design-branch, it retires without a question.

## Risk or cost
Small.

## Visual change
No
