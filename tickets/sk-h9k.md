---
id: sk-h9k
title: "Verify the house state-machine rule in fresh build sessions"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-08
closed: 2026-12-17
close_reason: "PR 9 merged as dde1a3b10b658b72b1df473928b014c42ca457b2 after all gates passed against main 35ecda2. Fresh build sessions were tested without a state-machine reminder and the demonstrated gaps are fixed in state-machine-skeleton.md. Project instructions in other repos stay with their own coordinators."
---

## For you
Check whether a builder follows the existing state-machine rule without a reminder from the coordinator.

## Why now
The rule already appears in principles, the dispatch brief, to-tickets, TDD and review standards. The December 8 note leaves the fresh-session acceptance test unverified. Repeating the rule would not provide that evidence.

## Touches
Use isolated server and browser examples with normal house instructions and no extra state-machine hints. Record the generated brief, declared transitions, tests and review findings. Check the current XState version lookup against the single rule in state-machine-skeleton. Assess whether a narrow automated check can catch omissions. Fix only demonstrated gaps in this repository.

## Leaves alone
No application repository edits, dependency upgrades, deployments or blanket status-field lint. Other coordinators own their project instructions.

## How to check
Verify a server transition table, pure step, refused illegal event and state exits. Check a modelled chart against its table when supplied. Verify a browser XState machine, thin adapter, current beta lookup while v6 is in beta and random-sequence tests. Seed a bypass and expect review to flag it. Run the catalog gate and record any untested case.

## Risk or cost
Fresh sessions cost time and model usage. A broad lint rule could misclassify simple data fields.

## Visual change
No

## Details
Original request and history, retained for reference. The scope above reflects the current audit.

## What to do
Make the house skills and the durable context state Ryan's standing preferences on state machines, so that a build session in any repo applies them without being told in each brief. Today the rule reaches a builder only when a coordinator writes it into the brief: in the brand CMS build (2026-12-07) the first builder wrote the draft-and-publish states as `if` and `case` checks, and Ryan had to ask for a machine afterwards.

## The preferences (Ryan, verbatim, 2026-12-07, brand-cms session)
- "yea we should be backing stateful features w/ state machines"
- "and the same xstate versino we're using in [the work app] for javascript stuff"
- "yea send the x-state coordinator a task to upgrade and create a pr and use beta 11 here, we should be staying up to date since it's in flux"

Earlier, same direction: 2026-11-25, "it's not an experiment, we're using it for our state machines for frontend, all features should use it if complex enough to make sure we're thinking through every state & transition & disallowing illegal ones".

## In plain rules
1. Server side: a feature with states (a flow with steps, a status, a mode, a draft and published pair) is backed by a declared state machine: a transition table as data, a pure step function that returns the next state and the effects, a refusal for an event the table does not have, tests that each state has a way out. No state decision by `if`, `case` or `cond` outside the machine. When the design pack has a model-checked chart, the table must match it and a test compares the two.
2. Browser side: JavaScript with states is an XState v6 machine: one machine file per feature, a thin hook adapter, unit tests and a random-sequence test. Vendored bundle, no npm step in the deploy build.
3. Version: stay on the newest XState v6 beta while v6 is in flux (6.0.0-beta.11 on 2026-12-07; the work app is on beta.3 and its upgrade was sent to the xstate-eval coordinator). A new repo starts on the newest beta. Check the npm `beta` dist-tag at the start of a piece of work; do not copy a call from an older beta without checking it.

## Where it should land (to check, not decided)
- `dispatch` brief template and `tight-spec` / `to-tickets` / `design-pack`: a ticket that adds a stateful feature names its machine.
- `code-review` Standards axis: a state decision outside a declared machine is a finding.
- `statechart` and `tdd`: the table-against-chart test and the random-sequence test.
- The house AGENTS.md and the per-repo AGENTS.md of the work app and brand-cms.
- A check where one is possible (see the `lessons` skill: prose alone did not stop the first builder).

## Acceptance
- [ ] A fresh build session that gets a ticket with a stateful feature and no word about machines in its brief builds a declared machine (server) or an XState machine (browser).
- [ ] The version rule is in one place and names how to find the newest beta, not a fixed number.
- [ ] Old text that calls XState an experiment or pins beta.3 is rewritten, not appended to.

## Notes
- 2026-12-08 claude: 2026-12-07 foreman coordinator: done in the skills (merged to main): the rule is binding and in one place (principles, state-machine-skeleton: house rule, XState v6 row with the version rule npm view xstate dist-tags.beta, chart-against-table test); the dispatch brief template carries it in Rules, so every brief has it; to-tickets names the machine; tdd names the machine tests; the research file no longer says v5 or no pick. code-review already had the binding rule in its standards baseline. Not done: the AGENTS.md of the work app and brand-cms (their coordinators own them); a mechanical check (lint for a status field with no machine nearby); acceptance line 1 is not tested with a fresh build session.
- 2026-12-17 docket: Backlog: No Go mark or approved epic after editing sk-h9k
- 2026-12-17 coordinator: Cleared stale claim after confirming the builder is idle, all five test sessions finished and the worktree is clean. Reviewed test/sk-h9k-machine-verification at 7675674a8df095f23e5fe1cf7a15a335753d8cc8. Four replays reproduced the findings, including the real runtime rejection missed by a substitute. Owner publication step sk-s-d956f5b3f914e7c1 links the review and draft. Do not start a duplicate build.
- 2026-12-17 user: Step sk-s-d956f5b3f914e7c1 checked: origin branch and PR 9 (open, base main) are both at 7675674.
