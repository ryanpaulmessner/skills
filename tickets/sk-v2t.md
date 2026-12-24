---
id: sk-v2t
title: "Factory fallback: out of Anthropic credits switches to cheaper GPT tiers"
type: feature
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 233: credit errors limit every anthropic/* model; fallback haiku → sonnet → opus → gpt-6.2-sol; complex slices fall back to gpt-6.3-astra; a Sol build's second fix round steps up to Astra."
stage: "end"
---

## For you
When Anthropic credits run out, builds go on with ChatGPT models and use the cheapest tier that won't cost more rounds. That's the owner's instruction (2026-12-19, relayed by docket's coordinator): 'when anthropic credits run out, switch back to chatgpt, but try to use lower tier models than astra to make it stretch, i can live w/ slower builds if they're cheaper, but don't use the lower tier model if its going to be both more expensive and slower in the long run'.

## Why now
Builds run on Anthropic API credit. Today:
- model_fallback.py LIMIT matches 429, rate limit, usage limit and quota, but not Anthropic's 'credit balance is too low' (HTTP 400/402). An out-of-credit build reads as an error, not a limit.
- Limits are recorded per model. A credit outage hits every anthropic/* model at once.
- factory.yaml's x-house.models.fallback is haiku → sonnet → gpt-6.3-astra → opus, so the first GPT step is the top tier.

## Touches
- model_fallback.py: treat 'credit balance is too low' as limit evidence, and mark every model of that provider limited (provider-wide), with a test using the real error text.
- factory/factory.yaml x-house.models.fallback, after the Anthropic entries: openai-codex/gpt-6.2-sol (newest Sol Pi lists) for normal builds. complexSlice fallback: gpt-6.3-astra. Chores: gpt-6-luna, chosen at launch by the coordinator per models.md.
- Step-up: a Sol build whose second fix round is for the same problem moves up to Astra, instead of waiting for three stuck rounds.
- models.md: replace 6.1-sol with 6.2-sol and state the tier rule. Pi also lists gpt-6.1-terra; leave it out unless its cost and quality are known.
- launch.py model show prints the new order.

## Leaves alone
The Anthropic order while credits last, Approve and merge rules, docket.

## How to check
A test screen with the credit error marks all anthropic/* entries limited and the next launch or fallback picks gpt-6.2-sol (gpt-6.3-astra for --complex). launch.py model show shows the order. The dispatch suites pass on both Pythons. verify-factory-stage-log passes if the step-up logs a stage event.

## Risk or cost
Medium. The fallback path runs only when credits fail, so test it with captured screens.

## Visual change
No

## Notes
Docket's coordinator will point docket's builds at it once it's in.
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Coordinator decision on the build's question: the Sol→Astra step-up triggers on the second fix round, with no same-problem mark (option A). Reason: round records only a Fix rounds counter, the stuck rule counts the same way, and it avoids a new loop.md field. A second round on Sol is the 'more rounds' case the owner wanted to avoid.
