---
id: sk-0kq.1
title: "Research: how to read remaining usage and reset time for each account"
type: decision
status: closed
priority: 2
parent: sk-0kq
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Resolved by research (builds/sk-0kq.1/report.md): every subscription quota is per account and readable with a reset time; Claude via the OAuth usage endpoint (see the note for each account)."
---

## For you
Wayfinder decision (research) on map sk-0kq. Nothing is built from it.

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
For each account we use (Claude Code on a Claude subscription, Anthropic API keys used by pi, Google AI Ultra used by agy and pi's google-ai-ultra provider, ChatGPT/Codex used by pi's openai-codex provider, and any Gemini API key), find whether remaining quota and reset time can be read programmatically: a CLI command, status line data, response headers, an account API, or only the limit error text. Note what each limit error says (which carry a reset time) and whether one account backs several harnesses (e.g. Ultra for both agy and pi). Primary sources only.

## Notes
- 2026-12-18 user: Resolved (research, report builds/sk-0kq.1/report.md): every subscription quota is per account and readable with a reset time. Claude via the oauth usage endpoint, agy via 'agy usage --json', Codex via codex app-server rateLimits. Omarchy's omarchy-agent-usage-{claude,codex,agy} --limits-only already return {label, percent, resetsAt}. Gaps: pi's google-ai-ultra third-party monthly allowance (a separate quota from agy, no reset time anywhere) and the Anthropic API key (per-minute headers plus a monthly spend cap, no quota). Unverified: whether pi's openai-codex login is the same account as ~/.codex. Ready to close.
