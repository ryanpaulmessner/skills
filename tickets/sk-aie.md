---
id: sk-aie
title: "Default builds to the Neon model once pi lists it"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "PR #160 merged at 1e9fe39; brief-template default is google-ai-ultra/gemini-4-neon in the main checkout; builds sk-aic and sk-xt9 launched pinned to Neon."
---

## For you
Owner asked (chat, 2026-12-17): why are builders still using Astra and not Neon? Dispatch defaults to openai-codex/gpt-6.3-astra (skills/dispatch/brief-template.md) and pi 1.10.0 lists no Neon model, so launch.py would refuse it.

## How to check
pi --list-models shows the Neon model; brief-template.md and models.md name it as the default; a launch pins it.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
