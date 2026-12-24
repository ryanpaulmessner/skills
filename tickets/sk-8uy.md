---
id: sk-8uy
title: "Open a spec ticket at sizing time and put spec questions in docket"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-81o","sk-xr6"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 188: tight-spec opens a Spec decision ticket at sizing time, later questions go on it via ask.py, and to-tickets turns it into the epic on approval; 5/5 live sessions each step."
kind: break_fix
---

## For you
A project-size spec in progress shows in docket from the moment it is sized. You get a spec (decision) ticket. Its open interview questions are docket questions you can answer away from chat, and any step only you can do is listed in Your steps. You no longer have to ask where a spec went.

## Why now
2026-12-18, via docket-chat (t2hd), under your rule that every stall is a process gap: you asked "what happened with our OFS work, I don't see it anywhere". `tight-spec` forbids tickets before spec approval, and its interview questions go only to chat, so the spec in progress was invisible. It was fixed by hand as sk-xr6 plus question sk-q-b66d22c3ccbea7ea. sk-81o (merged) already makes owner-only actions docket steps. This ticket covers the spec ticket itself and its questions.

## Touches
- `skills/tight-spec/SKILL.md`: at sizing time, for a project-size spec, open one spec ticket (`docket new --type decision`) in the main checkout. Filing it is not building, so it doesn't break the no-tickets-before-approval rule, which keeps applying to build tickets.
  - Any question the owner may answer away from chat goes to `ask.py question <spec ticket>`.
  - Owner-only steps go to `ask.py step` (per sk-81o).
  - On approval, `to-tickets` files build tickets linked to the spec ticket.
- `skills/to-tickets/SKILL.md` and `skills/tickets/SKILL.md` if they describe the order.
- Live wording check with `writing-for-agents` (Pi Sonnet works on this host).

## Leaves alone
Small-change specs (no ticket until approval), docket.

## How to check
In live sessions, a project-size spec interview opens a decision ticket and files its open questions in docket before approval. Before the change they stay in chat.

## Risk or cost
Low. One extra ticket per project spec.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
