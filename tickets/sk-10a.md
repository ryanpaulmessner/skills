---
id: sk-10a
title: "Dispatch skill is at its size cap: move Go queue detail to a file loaded on demand and retest the shortened bullets"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 93 at head 20687ce: dispatch SKILL.md 9,784 to 7,514 bytes; Go queue cases in go-queue.md behind a must-read wake checklist. Fresh sessions 5 of 5 on four scenarios after (empty board 0 of 5 before); 20 of 20 opened the reference."
---

## For you
The dispatch skill stops being squeezed every time a rule is added, and the rules that were shortened to make room are checked to still bind.

## Why now
2026-12-14: sk-mt0 and sk-0ji each had to shorten neighbouring Go queue bullets (Build, Slots, Hold, Next Go) to stay under the 9,800-byte cap (now 9,784). Only the new bullets were retested with fresh sessions; the shortened ones were proven earlier in their longer wording (duplicate owner asks, capacity holds, one ask one record). Two merges nearly exceeded the cap together.

## Touches
skills/dispatch/SKILL.md: keep triggers and the per-wake checklist; move the Go queue cases (needs_design, holds, slots, Next Go) to a reference file the skill names (as launch.md and closeout.md already are). Fresh-session tests for the earlier scenarios: owner hold beside an open ask or pull request, capacity wait, empty board sweep.

## Leaves alone
The rules themselves. scripts/check.py's cap. Other skills.

## How to check
Fresh sessions, 5 per scenario, on the moved text: no duplicate owner ask, no capacity hold, empty board files friction tickets. scripts/check.py passes with room to spare (state bytes).

## Risk or cost
A rule moved behind a pointer is read less often; the per-wake checklist must still name each case.

## Visual change
No

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
