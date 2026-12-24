---
id: sk-7r1
title: "launch.py fallback misses the Antigravity quota error and its reset time"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: ["sk-vat"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 193: launch.py fallback recognises the Antigravity quota (native message and the real screen) with its reset time; restart without --model skips a limited recorded model."
kind: break_fix
---

## For you
`launch.py fallback` recognises an Antigravity build's usage limit, so the model gets marked limited with its reset time and you don't have to mark it by hand.

## Why now
On 2026-12-18 the sk-y8q build (t2v1, `agy:gemini-4-carbon-medium`) stopped with hc's native error `Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 1h54m0s.` `launch.py fallback sk-y8q` refused with `no current provider limit error; inspect terminal`. The coordinator marked the model by hand.

Causes, from `launch.py` around line 1455:
- The antigravity branch calls `fallback.refusal(body)` without hc's native `status.msg`. The Pi branch passes it, and `LIMIT` matches it (`quota reached`).
- The agy screen has new wording: `⚠ You've reached your Google AI Ultra quota limit. Resets 3:32 PM.`, then the quota menu (`Upgrade your plan`, `Add AI credits`, `Switch model`, `Not now`, `Wait until quota resets 3:32 PM`, `Keyboard: …`). `AGY_QUOTA` (`individual quota reached`) and `AGY_QUOTA_OPTION` no longer match it.
- The mark has `until: null`: neither `Resets in 1h54m0s` nor `Resets 3:32 PM` is parsed into a reset time.

## Touches
- `launch.py` fallback, antigravity branch: pass the native error message the same way the Pi branch does.
- `model_fallback.py`: accept the new screen wording and menu options, and set `until` from either reset form.
- Tests with the captured screen and native message above.

## Leaves alone
The Pi path. The rule that a running agy build stays in place.

## How to check
Tests: the captured native message alone gets the model marked, and so does the captured screen alone. Both forms set `until` to the right time.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-18 user: Also in scope (2026-12-18, sk-y8q): 'launch.py restart <ticket>' without --model relaunched on the model recorded in loop.md (agy:gemini-4-carbon-medium), even though limited.json marked it limited and the host default had changed to anthropic/claude-sonnet-5-5. The new attempt (t2v5) hit the same quota at once. A restart without --model should skip a limited recorded model: use the host default, or the first unlimited fallback when the default is limited too, and say which it chose.
