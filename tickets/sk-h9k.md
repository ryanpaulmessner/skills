---
id: sk-h9k
title: "House skills and durable context: state machines back stateful features; XState stays on the newest v6 beta"
type: task
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-08
closed: null
close_reason: null
---

## What to do
Make the house skills and the durable context state Ryan's standing preferences on state machines, so that a build session in any repo applies them without being told in each brief. Today the rule reaches a builder only when a coordinator writes it into the brief: in the brand CMS build (2026-12-07) the first builder wrote the draft-and-publish states as `if` and `case` checks, and Ryan had to ask for a machine afterwards.

## The preferences (Ryan, verbatim, 2026-12-07, brand-cms session)
- "yea we should be backing stateful features w/ state machines"
- "and the same xstate versino we're using in reportsystem for javascript stuff"
- "yea send the x-state coordinator a task to upgrade and create a pr and use beta 11 here, we should be staying up to date since it's in flux"

Earlier, same direction: 2026-11-25, "it's not an experiment, we're using it for our state machines for frontend, all features should use it if complex enough to make sure we're thinking through every state & transition & disallowing illegal ones".

## In plain rules
1. Server side: a feature with states (a flow with steps, a status, a mode, a draft and published pair) is backed by a declared state machine: a transition table as data, a pure step function that returns the next state and the effects, a refusal for an event the table does not have, tests that each state has a way out. No state decision by `if`, `case` or `cond` outside the machine. When the design pack has a model-checked chart, the table must match it and a test compares the two.
2. Browser side: JavaScript with states is an XState v6 machine: one machine file per feature, a thin hook adapter, unit tests and a random-sequence test. Vendored bundle, no npm step in the deploy build.
3. Version: stay on the newest XState v6 beta while v6 is in flux (6.0.0-beta.11 on 2026-12-07; ReportSystem is on beta.3 and its upgrade was sent to the xstate-eval coordinator). A new repo starts on the newest beta. Check the npm `beta` dist-tag at the start of a piece of work; do not copy a call from an older beta without checking it.

## Where it should land (to check, not decided)
- `dispatch` brief template and `tight-spec` / `to-tickets` / `design-pack`: a ticket that adds a stateful feature names its machine.
- `code-review` Standards axis: a state decision outside a declared machine is a finding.
- `statechart` and `tdd`: the table-against-chart test and the random-sequence test.
- The house AGENTS.md and the per-repo AGENTS.md of ReportSystem and brand-cms.
- A check where one is possible (see the `lessons` skill: prose alone did not stop the first builder).

## Acceptance
- [ ] A fresh build session that gets a ticket with a stateful feature and no word about machines in its brief builds a declared machine (server) or an XState machine (browser).
- [ ] The version rule is in one place and names how to find the newest beta, not a fixed number.
- [ ] Old text that calls XState an experiment or pins beta.3 is rewritten, not appended to.

## Notes
- 2026-12-08 claude: 2026-12-07 foreman coordinator: done in the skills (merged to main): the rule is binding and in one place (principles, state-machine-skeleton: house rule, XState v6 row with the version rule npm view xstate dist-tags.beta, chart-against-table test); the dispatch brief template carries it in Rules, so every brief has it; to-tickets names the machine; tdd names the machine tests; the research file no longer says v5 or no pick. code-review already had the binding rule in its standards baseline. Not done: the AGENTS.md of ReportSystem and brand-cms (their coordinators own them); a mechanical check (lint for a status field with no machine nearby); acceptance line 1 is not tested with a fresh build session.
