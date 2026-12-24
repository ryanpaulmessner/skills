---
id: sk-0dz
title: "Close agy's quota menu before sending to an agy build"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-mav"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-18
close_reason: "Merged in PR 177: sends to agy builds Escape the quota menu and confirm an empty editor first; models.md covers agy quota stops."
kind: break_fix
---

## For you
Continuing or messaging an agy build that stopped on a quota error never picks an option from agy's quota menu. Today a message sent to one picked /upgrade and opened Antigravity's upgrade page in your browser.

## Why now
2026-12-18, 04:47Z: agy's Gemini five-hour quota hit 0% on builds t2pk (sk-82s) and t2pj (sk-h18). After the reset, the coordinator's `hc send <build> "continue …"` arrived while agy still showed its quota menu (upgrade, buy top-up credits, switch model, not now). The Enter selected the highlighted item: t2pk ran `/upgrade`, which opened the upgrade page in the owner's browser, and the message was lost. Escape closed the menu on t2pj, and a second send worked. Nothing was bought, but the menu also offers purchases.

## Touches
- `skills/dispatch/scripts/launch.py` (`round`, `fallback`, and a continue path if one is added) and any coordinator send to an agy build: when `hc get` shows antigravity in state error or blocked, read the screen and press Escape to close a menu before sending, then confirm an empty editor.
- `skills/dispatch/models.md`: an agy quota error ("Individual quota reached … Resets in <time>") is a usage limit. Record it, wait for the reset or ask the owner, close the menu with Escape, then continue. Never choose upgrade or top-up.
- Optional: `launch.py fallback` on an agy build recognizes this quota text, and a `continue` verb does the Escape-then-send safely.

## Leaves alone
Pi builds.

## How to check
With fakes: a send to an antigravity terminal whose screen shows the quota menu sends Escape first and refuses if the editor is not empty afterwards. Live, at the next agy quota stop: the build continues without anything being selected.

## Risk or cost
Low. Prevents accidental purchase prompts.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
