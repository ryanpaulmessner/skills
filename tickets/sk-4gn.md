---
id: sk-4gn
title: "closeout.py retire --keep never leaves a bare hold: it files the owner's step or question and holds on the owner, or holds on a ticket"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 67. Owner ran the trial step sk-s-9ae5faa912fd1b68 on 2026-12-14: bare --keep printed the one-line refusal naming the three forms, exit 2. The real retire --keep --step created the step on his screen and held on the owner. Follow-up on duplicate owner actions is sk-1kz."
---

## Incident
2026-12-14, owner to the docket coordinator: 'are you stalled? we need to keep banging away at skills/docket until agents only stop when there is no work left or we park them; i see two tickets marked go for docket and nothing building'. Two built-and-installed docket tickets waited on his trial under holds with a prose reason and no question. The same happened here earlier that day: 'retire --keep "<reason>"' holds with waits_on unset, and sk-2f2.2, sk-nda.18 and sk-yu2 sat that way; the coordinator filed the owner's step by hand, sometimes late. go-state.py now lists such holds as stale_holds, but nothing makes the close-out produce the ask.

## Build
- closeout.py retire --keep requires one of: --step '<what the owner should try and see>' [--copy '<command>'] (creates the docket step with --then, holds with --waits-on owner, prints the step id); --question … for a choice; or --waits-on <open ticket id>. A bare --keep '<reason>' is refused with one line naming the three forms.
- closeout.md step 8 and the Try it text say the same in a clause.
- Hook half (not here): the Stop hook refusing a coordinator stop while go-state.py lists stale_holds is dotfiles' (hooks/stalled-go.py); sent to its coordinator.

## Acceptance
- [ ] Tests with fake docket: each form creates the right record and hold; bare --keep refused with nothing changed; --waits-on a closed ticket refused
- [ ] One real retire --keep --step on this ticket: the step appears on the owner's screen and the hold shows waits_on owner

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
