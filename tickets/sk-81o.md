---
id: sk-81o
title: "Record owner-only actions as docket steps, not chat text"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-18
close_reason: "Merged in PR 172: owner chat files owner-only actions as docket steps through ask.py."
kind: internal
---

## For you
When work waits on something only you can do, such as running `/tight-spec` on a spec ticket, it shows up in docket under Your steps. Today it can just be said in chat and never get recorded.

## Why now
Owner request relayed by docket-chat (t2hd), 2026-12-17. Owner-chat filed 8 spec tickets (docket-xg4.15 to .22) and told you in chat to run `/tight-spec`, and nothing reached docket. Owner-chat couldn't file the step itself: the guard (`role_commands.py` in dotfiles' claude-hooks) refuses `docket step create` outside a coordinator.

The skills contradict each other:
- `tickets/SKILL.md` says "chat and coordinator use `ask.py` for questions and steps" (`ask.py step <id>`).
- `dispatch/chat.md` says to leave steps to the coordinator.
- `to-tickets` and `tight-spec` never say to record the owner's next action as a step.

## Touches
- `skills/dispatch/chat.md`, `skills/tickets/SKILL.md`: one rule for who files an owner step.
- `skills/to-tickets/SKILL.md` and `skills/tight-spec/SKILL.md` handoff: when the next action is the owner's (for example, a spec ticket that needs `/tight-spec` with him), file it as a step on that ticket, never as chat text only.
- If chat files steps: check that `ask.py step` works from an owner-chat terminal under the guard; dotfiles' `role_commands.py` keeps blocking a bare `docket step create`.
- If the coordinator files them: chat sends the coordinator one `hc send` naming the ticket and action, and the coordinator files it with `ask.py step`.

## Decision for the owner
Should owner-chat file owner steps itself through `ask.py step`, which already enforces one ask per ticket the same way chat's questions do? Or should it route each step through the coordinator? Recommendation: chat files them through `ask.py`. A step is an owner ask like a question, which chat already files, and routing through the coordinator fails whenever the coordinator is offline.

## Leaves alone
Who completes steps (only the owner). Claims, holds and launches stay with the coordinator.

## How to check
In a scratch docket repo, an owner-chat terminal files a step with the chosen path and it appears in docket's Your steps. A bare `docket step create` from chat is still refused. The skill text names the path in each of the four files.

## Risk or cost
Low. Skill text, plus possibly one guard allowance.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 user: Owner answer sk-q-e57ccc1c5464744d: owner chat files the step itself through ask.py step (one ask per ticket, like its questions). Build: make chat.md, tickets, to-tickets and tight-spec say so; confirm ask.py step works from an owner-chat terminal under the guard (bare docket step create stays blocked).
- 2026-12-17 user: Coordinator review of ad57ba0: Standards and Spec pass. Five skill files agree that owner-only actions become steps filed through ask.py step from owner chat or coordinator. Scratch probe: bare docket step create blocked for owner-chat, ask.py step allowed and filed. Held for the live wording sessions per sk-q-2a860a5fd298f16d.
