---
id: sk-0kq
title: "Choose harness and model per session type, and track usage per account"
type: epic
status: open
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:map"]
created: 2026-12-18
closed: null
close_reason: null
---

## For you
Wayfinder map: choose harness and model per session type quickly, and track usage per subscription and API account, so we stop stalling when one runs out. Round 1 settled the destination (sk-q-3f7368767e34244f). Decision tickets are its children; research runs first.

## Why now
2026-12-18: Google AI Ultra hit its monthly allowance, Codex its usage limit and agy its quotas. The fleet was switched by hand three times in one day (Neon, then Carbon, then pi/Haiku), and coordinator-started builds couldn't be moved at all.

## Touches
Planning only: decision tickets under this map.

## Leaves alone
Code: decisions only until the destination is reached.

## How to check
The map reaches its destination, and every decision is closed with a note.

## Risk or cost
Planning cost only.

## Visual change
No

## Details
### Destination
An approved spec, with design pack, built on the OFS factory (sk-xr6). It covers: worker files naming harness and model for every session type (builds, repo coordinators, the global coordinator, owner chats, issue chats); an x-house account table (each subscription or API key, its quota and reset); one command that shows remaining usage per account and switches a session type; and usage marks shared across desktop, work_mac and my_mac.

### Notes
Related: sk-xr6 (OFS factory; sk-xr6.3 moves the builder model into the factory), sk-kq3, sk-syi. Facts: dispatch keeps per-host limited.json marks with "until": null even when the provider says "Resets in 1h54m". coordinator-start hardcodes claude unless a session-agent label says pi.

### Decisions so far
- Research: how to read remaining usage and reset time for each account (sk-0kq.1): readable per account with reset times via Omarchy's usage collectors, except pi's google-ai-ultra allowance and the Anthropic API key.
- Research: what each harness supports for choosing and switching models (sk-0kq.2): all start on a chosen model and can resume on another; /model is not a safe switch; agy and codex lack a guard outside builds.
- Which accounts we have, what each costs, and the order to spend them (sk-0kq.3): five accounts (Claude Max, Anthropic API, Ultra in agy, Ultra third-party, Codex). Builds spend agy, then Codex, then Ultra third-party, with the API last and capped at $100/month. Claude Max is reserved for coordinators and chats.
- Research: read remaining API credits and paid spend separately (sk-0kq.7): no balance API anywhere. The credits-first, paid-only $100 cap must be tracked locally from recorded credit grants and gross cost.

### Not yet specified
- A panel for usage: a Herdr mod or the docket window footer, after the command exists.
- How the command switches running sessions of each type, once the switching policy (sk-0kq.5) and harness facts (sk-0kq.2) are in.

### Out of scope
- Tokens and cost per session over time: round 1 put this after the destination, so it is a later effort.

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
