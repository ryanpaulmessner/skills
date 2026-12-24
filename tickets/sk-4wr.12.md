---
id: sk-4wr.12
title: "ask.py refuses every question in a repo with no pull-request source"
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
close_reason: "Merged in PR 155: ask.py files asks when git lists no GitHub remote; trial check 4 passed with it"
---

## For you
In a repo with no GitHub remote, a build's question never reaches docket. docket stalled reports the global skipped read 'Pull request read skipped.' (a plain string), and ask.py's open-ask lookup raises on any skipped read mentioning pull requests, so ask.py question refuses. Found by trial check 4 (sk-4wr.8 round 3, 2026-12-17 15:22 UTC): the scratch coordinator got the build's question with chat closed and could not file it. Dispatch supports repos without a forge, so their asks must still file.

## How to check
With fakes: in a repo whose docket stalled report has the global 'Pull request read skipped.' and no remote, ask.py question files one question; with a remote whose pull read failed, it still refuses (the existing safety). Then rerun trial check 4 in a scratch Pi pair (chat closed, a build sends a question): exactly one new open docket question for that ticket.

## Visual change
No
