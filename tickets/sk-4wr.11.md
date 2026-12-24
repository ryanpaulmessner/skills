---
id: sk-4wr.11
title: "Headless pair start leaves the chat tab unnamed"
type: bug
status: closed
priority: 2
parent: sk-4wr
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in PR 152: a headless pair start names newly started tabs coordinator and chat after flushing the JSON reply"
---

## For you
Starting the pair headless (coordinator-start --pair --headless --json, as the docket window does) leaves the chat tab with Herdr's default name, e.g. 'skills / 3', instead of 'chat'. The interactive start names it. You then cannot tell which tab is chat.

## How to check
With fakes: a headless pair start renames the new chat tab to the same name the interactive start uses, and a second call (existing chat) leaves names unchanged. Live: on 2026-12-17 06:53 UTC a headless start made chat t2fx in a tab named 'skills / 3'.

## Visual change
No

## Notes
- 2026-12-17 coordinator: Filed under sk-4wr so its build's publication gate hosts the trial day for sk-4wr.8 (owner said a 'Go any ticket' step was not workable).
