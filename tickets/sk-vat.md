---
id: sk-vat
title: "Mark a usage limit seen on a new build's first turn so the next launch skips it"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-0l2"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 182: a usage limit on a new build's first turn is marked in limited.json so the next launch skips it; per-repo list dropped for the factory (sk-xr6 Q8)."
kind: break_fix
---

## For you
A new build never starts on a model that's out of quota. Each repo can name the models to try, in order, when the default is limited.

## Why now
2026-12-18, from the owner on work_mac's owner chat (relayed by docket's coordinator t2j6; full report with work_mac/t19): the dispatch brief template's default model is still an exhausted one. On this desktop, `brief-template.md` line 1 says `google-ai-ultra/gemini-4-neon`, and Pi's Neon refuses with a 429 for the monthly allowance. `launch_model()` already skips a model marked in `limited.json`, but a limit only gets marked once a build has hit it. The fallback list (`~/.local/state/dispatch/fallback`) is per host, not per repo.

## Touches
- `skills/dispatch/scripts/launch.py` `launch_model()` / `default_model()` and `model_fallback.py` `order()`: an optional per-repo fallback list (for example in the repo's docket config or a file in the main checkout) ahead of the host list.
- Marking a limit seen at startup: when a new build's first turn fails with a usage limit, mark it, so the next launch skips it.
- `brief-template.md` line 1 and `models.md`: the template default is only the last resort. Say how the host default (`launch.py model set`) and the per-repo list take precedence.
- First confirm on work_mac what failed there. Its host default and fallback file may differ.

## Leaves alone
Live builds' models, billing, and owner-set limits.

## How to check
With fakes: with the default marked limited and a per-repo list, `launch.py go` without `--model` picks the first unlimited entry in the repo list. A first-turn 429 marks the model.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-18 user: 2026-12-18 coordinator: scope narrowed after Ryan accepted sk-xr6 Q8 (sk-q-b66d22c3ccbea7ea, 'yes to both'): the per-repo fallback list moves into the shared factory, so this ticket drops it and keeps first-turn limit marking plus the models.md last-resort note.
