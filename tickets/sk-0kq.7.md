---
id: sk-0kq.7
title: "Research: read remaining API credits and paid spend separately"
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
close_reason: "Resolved by research (builds/sk-0kq.7/report.md): no credit-balance API; the credits-first, paid-only cap is tracked locally from recorded grants and gross cost."
---

## For you
Wayfinder decision (research) on map sk-0kq. Nothing is built from it.

## Why now
Ryan has about $200 of free Anthropic API credits and wants the switching feature to use existing credits first, outside the $100/month cap (sk-q-24d2146450c337b6).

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
Can the remaining Anthropic API credit balance (free or prepaid credits) and month-to-date paid spend be read programmatically, separately, and how (Admin API, console endpoints, billing headers)? Same question for any credits on the other accounts (Google, OpenAI). Primary sources only; never print keys.

## Notes
- 2026-12-18 user: Resolved (research, report builds/sk-0kq.7/report.md): no provider exposes a credit balance by API. Anthropic's Admin cost endpoint gives only gross spend before credits, 4-24h late, and needs a separate Admin key. Credits are spent first and DO count toward Anthropic's own monthly spend limit, so a credits-excluded $100 cap must be enforced locally: record each credit grant and its refresh date, and compute paid = max(0, cost since refresh - grant). Google labels credit rows only in the Cloud Billing BigQuery export; OpenAI has costs and spend-limit endpoints but no balance. Ready to close.
