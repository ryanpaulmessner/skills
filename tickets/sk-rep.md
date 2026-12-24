---
id: sk-rep
title: "Design pass: split the coordinator loop from the session the owner talks to"
type: decision
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Proposal delivered in builds/sk-rep/plan.md (two rounds). Owner chose the split on 2026-12-15 (sk-q-e3cbe037e7ad771e). Follow-up work filed as epic sk-4wr with children sk-4wr.1 to sk-4wr.8 in Backlog."
---

## For you
A design pass that decides whether dispatch and orient split one coordinator session into two roles, and how. You get a proposal with options to choose from; nothing is built by this ticket.

Role 1, coordinator: a loop with no owner chat. It launches builds, closes out, runs gates and merges, and speaks to you only through docket records.

Role 2, owner-facing session: answers you from the records, files tickets, questions and notes. It never launches, merges or holds.

## Why now
You asked on 2026-12-15 (relayed by the docket coordinator, t1fx): "i am wondering if we should separate out the roles of the coordinator with the session the owner communicates with?" In docket the coordinator session is also where you type, so your messages interleave with dozens of build reports, your questions wait behind publishes and gates, and answers get buried. You asked for an inbox the same day (docket-y88, design question docket-q-89c27a7be9404517). The docket coordinator recommends the split. The skills coordinator sees the same interleaving here.

## Touches
A design document only. It must settle:
- Single writer per action, so two agents never act on one ticket: which role owns launch, hold, release, close-out, merge, ticket filing, questions and steps.
- How your spoken instructions reach the coordinator: tickets and notes, not relayed chat.
- Which Stop hook applies to which role (the stalled-Go hook today assumes one session does both).
- How much of close-out moves from the agent into scripts: combined gates before publish, merge after Approve, install.
- How the roles are named and found in Herdr (role labels) and what orient reports for each.
- How this fits docket-y88 (the inbox), so the two designs do not overlap.

## Leaves alone
dispatch and orient skill text, scripts, hooks and docket itself. Changes come as follow-up tickets after you choose an option.

## How to check
Read the proposal: each point above has a decision with a reason, each action in the dispatch state machine has exactly one owning role, and one worked day (your instruction, a build report, a pull request, a merge) is traced through both roles.

## Risk or cost
One design round. No behaviour changes. The cost of not deciding is that the interleaving continues in every coordinator session.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: Proposal is written (builds/sk-rep/plan.md); the owner chooses an option before any follow-up ticket is filed.
