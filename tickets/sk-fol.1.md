---
id: sk-fol.1
title: "Rewrite dispatch over hc"
type: feature
status: closed
priority: 2
parent: sk-fol
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "dispatch rewritten over hc; three build rounds, independent review, watched end-to-end run passed; merged as skills PR #3"
---

## What to build

Spec decisions 13 to 20 and the root half of 22. `dispatch` becomes a thin skill over `hc`: the coordinator (Claude Code) starts a pi build with `hc run --bg` in the build's worktree, as a child of its own terminal, in its own Herdr space named after the build, labelled with its ticket id, started so it outlives the coordinator. The brief is the first message. The build writes its report to the briefed path, then tells the coordinator with `hc send`; a build's question goes to the coordinator, which asks Ryan and sends the answer back. Keep the house content: brief template, model and billing policy, usage-limit rules, the three-round stuck-review rule and the close-out checks. The standing rules every brief repeats live once in the skill and go at the top of each brief; no herdr-core template. A restarted coordinator finds its builds by label, reads report files already written and sends each live build its new address. Tell agents to read `hc --skill` before driving terminals; do not copy its text. Update the build-session line in the root `~/dev/AGENTS.md`. `devserve` keeps reading its owner name from the same environment variable, which the launch command sets.

Left to the builder: label names beyond the ticket and space labels, and how a usage limit is detected.

## Interfaces

Produces, for `orient`: every build terminal carries a ticket-id label and the coordinator as parent, readable from `hc ls`.

## Build session states (from the design pack)

```mermaid
stateDiagram-v2
    [*] --> Launching: "hc run returns"
    Launching --> Working: "first message sent"
    Launching --> Failed: "first message not sent"
    Working --> NeedsCoordinator: "blocked status, question, or done with no report"
    NeedsCoordinator --> Working: "coordinator sends an answer"
    Working --> Reported: "report received and file exists"
    Reported --> InReview: "coordinator starts close-out"
    InReview --> Working: "review returns findings"
    InReview --> Closed: "review passes, commit authorized"
    Working --> Failed: "error, exit or usage limit"
    Failed --> Working: "coordinator continues it"
    Failed --> Closed: "Ryan abandons it"
```

## Acceptance

- [ ] End to end, with Ryan watching, on a scratch ticket in a scratch worktree: the coordinator dispatches a build; the app shows a new space for it; `hc ls` filtered by the ticket label lists it with the coordinator as parent; the report arrives as an `hc` message and the report file exists at the briefed path; close-out runs; the terminal and space are gone afterwards.
- [ ] In that run no tmux server was started and no `foreman` command other than ticket and document verbs ran (from the coordinator's transcript).
- [ ] The build is made to ask a question: the coordinator shows it to Ryan, and his answer reaches the build without Ryan typing into the build's terminal.
- [ ] A build that reports "done" without a report file is treated as needing the coordinator, not as reported.
- [ ] Trust prompt: try to make pi show it in a fresh worktree without editing pi's trust settings, and record what Herdr reports. The skill names the fallback: a build that stops without a report is read and raised.
- [ ] A screenshot of the app with the build's space is kept as evidence.
- [ ] The skills check script passes.

## Notes
- 2026-12-13 user: 2026-12-12 round 2 (b3b525a) addresses every round 1 review finding; skills PR #3 opened as draft. Remaining: the watched end-to-end run. Hook now allows hc rm; scratch terminal t7 removed by the coordinator.
- 2026-12-13 user: 2026-12-12 watched end-to-end run passed with Ryan answering the question: launch, startup check (also caught two failed launches with a model pi was not logged in to), question and answer round trip, report file and message, close-out, terminal and space gone. Evidence in builds/sk-fol.1/evidence. Round 3 asked for three wording fixes (review-r2.md).
