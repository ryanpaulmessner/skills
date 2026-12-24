---
id: sk-0kq.4
title: "Default harness and model, and fallback chain, for each session type"
type: decision
status: open
priority: 2
parent: sk-0kq
blocked_by: ["sk-0kq.2","sk-0kq.3","sk-0kq.7"]
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:grilling"]
created: 2026-12-18
closed: null
close_reason: null
---

## For you
Wayfinder decision (grilling) on map sk-0kq. Nothing is built from it.

## Why now
Charted from round 1 (sk-q-3f7368767e34244f, answered "yes to all").

## Touches
Planning only.

## Leaves alone
Code.

## How to check
A resolution note records the answer and the ticket is closed.

## Risk or cost
Planning cost only.

## Visual change
No

## Details
## Question
For builds, repo coordinators, the global coordinator, owner chats and issue chats: the default harness and model, the fallback chain when its account runs out, and any per-task rules (Opus for really complex slices, Fable after stuck reviews). Uses the account order and what each harness can switch.

## Notes
- 2026-12-18 user: Input from Ryan (sk-q-24d2146450c337b6): about $200 of free Anthropic API credits exist now, so builds stay on the API (Haiku/Sonnet) and burn them. For the switching feature: spend existing credits first. Credits do not count toward the $100/month API cap; the cap applies to paid spend only. Also from agy usage: Antigravity has a separate 'Claude and GPT models' pool on the Ultra plan (5-hour and weekly windows) that isn't in .3's spend order yet.
