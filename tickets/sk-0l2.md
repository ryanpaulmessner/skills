---
id: sk-0l2
title: "Fallback's /model switch arrives wrapped, so Pi never switches"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: ["sk-h4j"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 179: Pi slash commands are typed unwrapped with hc keys (fail closed on an unverified editor), so fallback can switch models; models.md recipe updated."
kind: break_fix
---

## For you
`launch.py fallback` actually switches a Pi build's model when the coordinator runs in Herdr. Today it cannot. The `/model` command arrives wrapped as a message, so Pi sends it to the limited model as a prompt instead of running it.

## Why now
2026-12-18: the dotfiles coordinator (t2j8) ran `launch.py fallback dot-vu4`. It printed "unconfirmed model switch to openai-codex/gpt-6.3-astra". From a coordinator terminal, `hc send` wraps the text as `<hc from=…>/model …</hc>`. Pi took that as a prompt and sent it to the limited Gemini model, which returned a second 429. t2j8 recovered with `launch.py restart --model`. `hc send` has no raw option (`hc send --help`: only --force, --if, --wait, --timeout). The skills coordinator hit the same thing on sk-mav earlier the same day and switched by hand with `hc keys`.

## Touches
- `skills/dispatch/scripts/launch.py` `fallback` `send()` (~line 1376): send `/model <target>` and `/bifrost pin` unwrapped. Choose between:
  - typing the command with `hc keys` (one key per character, plus `space` and `enter`), confirming the editor is empty first;
  - a raw send in Herdr, filed as a Herdr ticket instead (Herdr owns the wrapper).

  Keep the continuation message on `hc send`: a wrapped prompt is fine there.
- `skills/dispatch/models.md`: the in-place switch recipe says `hc send <address> "/model <provider/model>"`. Change it to the same unwrapped method.
- Tests in `test_launch.py` with fake `hc`: fallback types the slash command unwrapped, and still uses `hc send` for the continuation.

## Leaves alone
Herdr's wrapper behaviour, and the agy path (`agy_screen` and restarts).

## How to check
- With fakes: `fallback` on a limited Pi build issues no `hc send` whose text starts with `/model` or `/bifrost`.
- Live, at the next Pi limit: `fallback` confirms the switch and the build continues.

## Risk or cost
Low. Typing key by key is slower but only runs for short commands.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
