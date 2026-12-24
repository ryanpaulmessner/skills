---
id: sk-vaj
title: "house-guard tests use --merge examples, ahead of dotfiles refusing squash and rebase merges"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 237: house-guard test merge examples use --merge/-md; passes against today's hooks and dot-qot's."
stage: "end"
---

## For you
The house-guard test stays green when dotfiles' merge guard starts refusing squash and rebase merges (dot-qot, docket merge-strategy spec decision 22).

## Why now
Asked by dotfiles' coordinator 2026-12-19. pi/house-guard/test.ts uses 'gh pr merge 42 --squash' (line 558, the allowed merge with a pin; line 627, a block case that expects the pin message) and '-sd' (line 601, an allowed spelling) as merges the hook accepts. Once dot-qot lands, the guard refuses them, and the test goes red.

## Touches
pi/house-guard/test.ts only: switch the squash and -sd examples to --merge and -md (both pass today's hook and dot-qot's). Keep the block case at 627 testing the missing pin, not the squash flag; keep line 632's list free of --squash for the same reason.

## Leaves alone
index.ts and agy-hook.py: they don't check merge flags, they run the dotfiles hooks.

## How to check
node pi/house-guard/test.ts passes against today's hooks, and again once dot-qot is installed.

## Risk or cost
None: tests only.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: From dot-qot's build: 33 failing lines in test.ts against the new guard. :558 (merge constant uses --squash), :601 (spellings include --squash and -sd), :627 and :632 (they expect other refusal reasons, but --squash is now refused first with 'Use --merge'). Cover all of them: every allowed example uses --merge or -md, and every block case that tests another reason must not use --squash. Tell dotfiles' coordinator when this merges.
