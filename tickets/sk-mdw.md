---
id: sk-mdw
title: "Focusing a repo from docket starts both sessions and opens chat"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 140 merged: coordinator-start --pair works headless (two-role JSON) and with --focus --expect (starts missing chat, focuses chat); tabs renamed coordinator and chat, also beside a plain shell. Tried for real on the skills space. 396 tests pass."
---

## For you
Focusing a repo from docket starts or reuses both sessions for that repo, the coordinator and your chat, and puts you in chat. Each tab in the space says which role it holds. Your words, relayed by the docket coordinator on 2026-12-17: "when we focus a terminal session in docket now, I'd like for us to launch both coordinator and chat sessions ... and when we focus, we should focus the chat session; also we should make sure that the tabs get renamed in their spaces to specify what the role of that attached agent session is".

Docket calls `coordinator-start` in two ways that `--pair` refuses today. Skills makes both work:
- `coordinator-start <repo> --pair --headless --json` (a far machine's Start) ensures both roles without the window and prints one JSON line: `{"coordinator":{"address":"…","role":"coordinator"},"chat":{"address":"…","role":"owner-chat"}}`. Existing `--headless --json` without `--pair` keeps printing `{"address":"…"}`.
- `coordinator-start <repo> --pair --focus --expect ADDRESS` (local Focus): ADDRESS must be that repo's live coordinator; chat is started in the same space if missing, then chat is focused. Without `--pair` the current behaviour stays.
- Tab names: the coordinator's tab is named `coordinator` and chat's `chat` in their space, set at start and applied to sessions that are already live when paired.

## Why now
Your request of 2026-12-17. The docket side (calling these and focusing chat) is the docket coordinator's ticket and depends on this one.

## Touches
`skills/dispatch/scripts/coordinator-start` and its tests; the pair lines in `skills/dispatch/chat.md` or `launch.md` if they describe the old refusal.

## Leaves alone
Docket's calls (its own ticket); the global coordinator; how a coordinator recovers an ended session.

## How to check
On this PC, with only the coordinator live: `--pair --focus --expect <coordinator address>` starts chat in the same space, focuses it, and both tabs show their role. `--pair --headless --json` prints both addresses and roles. Repeating either starts nothing new.

## Risk or cost
Small to medium. Every Focus from docket goes through this; a fault would start a duplicate chat or focus the wrong tab. The existing duplicate refusal stays.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
