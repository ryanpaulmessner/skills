---
id: sk-wn3
title: "design-pack step 4: every structure or navigation option comes with a rough mockup"
type: bug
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
close_reason: "Merged in PR #282: design-pack step 4 pictures every structure or navigation option before asking; drill 0/5 to 5/5."
stage: "end"
---

## For you
Whenever a design pack asks you to choose a structure or a navigation option, each option comes with a rough mockup. You never get a words-only question to misread.

## Why now
Owner correction, 2026-12-20, relayed by docket-chat: structure and navigation options put to the owner must each come with a rough mockup, because words-only questions get misread. design-pack SKILL.md step 4 says 'ask the user to run /information-architecture before the mockups', which contradicts that. It needs a rewrite, not an appended note. Background and docket's matching check: docket ticket docket-fbu.

## Touches
skills/design-pack/SKILL.md step 4 (lines 88-93): rewrite it so the structure or navigation options are drawn as rough mockups, one per option, and put to the owner as a pictured choice. The information-architecture step, if kept, runs on the agent's side and feeds those mockups; it isn't a words-only owner question. Check that the flow skill's mention of /information-architecture doesn't contradict the new step.

## Leaves alone
Repo rules on mockups; docket's check (docket-fbu).

## How to check
Three fresh read-only sessions are given a spec that changes navigation and the design-pack skill. Each plans one rough mockup per structure option before asking, and none plans a words-only structure question. Record the baseline with the old text. scripts/check.py passes.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-20 docket: Backlog: Created without an approved epic
