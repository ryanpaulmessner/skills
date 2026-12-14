---
id: sk-nda.16
title: "tickets skill: onboarding a repo is docket init --adopt, docket check, docket repo request; agents never edit the owner's config"
type: task
status: closed
priority: 2
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 54. Fresh sessions 0/5 to 5/5 giving the three onboarding commands in order and leaving the owner config alone; 5/5 handled the not-in-config warning. The same commands were followed for GW2 on 2026-12-14."
---

## Incident
2026-12-14, from the docket coordinator (t1): merged and installed in docket. Onboarding is now 'docket init --adopt' (for an existing tickets folder), then 'docket check', then 'docket repo request'; the owner adds the repo from the window and agents never edit his config. 'question new', 'step create' and 'hold' warn on stderr when the repo is not in his config. Files already tracked in a [docs] legacy folder pass check; new ones are refused. 'docket --skill' has an onboarding section. The skills still say only that onboarding needs the owner's approval in the main checkout, and this coordinator has two pull requests (GW2 1, We Go Next 15) that never reached the owner's Pull requests screen because their repos are outside his config.

## Build
- tickets skill (and the one line in dispatch that mentions adoption): the three commands in order, who does what, and what the stderr warning means: an ask filed in a repo outside the config will not reach the owner; request the repo or ask in chat.
- Read 'docket --skill' and each command's --help on the installed docket; describe only what is installed. Point at 'docket --skill' rather than restating it.

## Acceptance
- [ ] Fresh sessions before and after, 5 each: asked to get a pull request in an unconfigured repo in front of the owner, the session requests the repo (or says chat) and does not edit the config or file a merge question
- [ ] check.py passes within budget; dispatch SKILL.md stays under 9,800 bytes
