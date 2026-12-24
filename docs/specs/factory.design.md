# Design pack: Open Factory Spec drives the work (phase 1)

Spec: docs/specs/factory.md · Ticket: sk-xr6 · Drawn at: skills bd8ac7d · Legend: green = added,
amber = changed, red = removed

## Data

Skipped: the spec changes no table or column. Docket keeps no database.

The file records that change, for orientation:

| Record | Change |
| --- | --- |
| Shared factory (new, skills) | `factory.yaml` with blueprint and `x-house` rules, plus `workers/coordinator`, `workers/builder` (and `workers/reviewer` if review becomes a worker) |
| Per-repo factory file (new, each repo) | Names the repo and its local differences (docket: Mac check on work_mac) |
| Loop record `builds/<ticket>/loop.md` | + append-only stage log: time, from, to, reason, evidence, foreman address, `off-graph` mark; + events (fallback, recovery, hold) |
| Ticket `stage` field | Now set by the foreman on each stage change (used today in only 3 tickets across skills, docket, dotfiles) |
| Host model state | - per-host default file (`launch.py model set`); - per-host fallback list; out-of-quota marks (`limited.json`) unchanged |

## State

### Now: the build terminal inside a stage

From: dispatch `SKILL.md` "Observe and steer" table, at skills bd8ac7d. Unchanged by this spec
(decision 14). It runs inside the proposed build, review and correct stages.

```mermaid
stateDiagram-v2
    [*] --> launching: "hc run with the brief"
    launching --> working: "native startup confirmed"
    launching --> failed: "exit or no startup by deadline"
    working --> needs_coordinator: "blocked, question, or done without report"
    needs_coordinator --> working: "Ryan's answer sent"
    working --> reported: "report message and file"
    reported --> in_review: "close-out starts"
    in_review --> working: "review findings, next round"
    in_review --> closed: "review passes"
    working --> failed: "error, exit or usage limit"
    failed --> working: "continued with a model or fix"
    closed --> [*]
```

### Now: stage order

From: no code. Stage order lives in prose across dispatch `SKILL.md` (Go queue), `launch.md`,
`closeout.md` (Sent back, Close out) and `models.md`. Nothing records the stage a build is in; the
2026-12-13 blueprint (dotfiles `builds/dot-dev/blueprint-draft.yaml`) is not read by anything.

### Proposed: factory blueprint stages

Drawn by hand from the spec's decisions 8, 9, 13 and 18. Not yet model-checked: the `statechart`
skill is owner-invoked, so the check is a step for Ryan (see below). Every node is new (green) as a
recorded stage; gates are amber because they reuse existing docket approvals.

```mermaid
stateDiagram-v2
    classDef added fill:#1f4d2e,stroke:#4ade80,color:#e5ffe9
    classDef changed fill:#4d3b12,stroke:#fbbf24,color:#fff6dd

    [*] --> select: "Go given (gate: Go)"
    select --> prepare: "claimed, capacity free"
    prepare --> design: "visible change"
    prepare --> build: "no visible change"
    design --> build: "Ryan picks a pictured option (gate: design question)"
    design --> design: "Ryan asks for another round"
    build --> review: "report message and file"
    review --> correct: "findings"
    correct --> review: "fix round reported"
    review --> build: "sent back (failed checks, conflicts with base)"
    review --> try_it: "passes, visible change"
    review --> publish: "passes, no visible change"
    try_it --> build: "Ryan finds a problem"
    try_it --> publish: "Ryan accepts the head"
    publish --> merge_approval: "pull request open at head"
    merge_approval --> integrate: "Ryan approves this head (gate: Approve)"
    merge_approval --> review: "head changed, approval void"
    integrate --> close_out: "merge verified"
    close_out --> [*]: "records pull request carries the stage log"

    class select,prepare,build,review,correct,try_it,publish,integrate,close_out added
    class design,merge_approval changed
```

Not stage changes (logged as events inside the current stage, decision 18): usage-limit fallback,
recovery and resume, holds, needs coordinator. Abandon is a stage change to `end` from any stage,
left off the chart to keep it readable.

Rules the check must hold (from the spec):

1. No build reaches select without Go.
2. Nothing reaches integrate without Ryan's Approve on the current head; a changed head returns to
   review.
3. A visible change passes design before build, and try-it before publish.
4. Every stage change, including an off-graph one, is written to the stage log before the next
   action.
5. `end` is reachable from every stage.

Formal check: recommended. The graph guards merges to protected branches. Property: no path reaches
integrate unless the last Approve names the current head.

Owner step: run `/statechart` on this graph with rules 1–5 before approving the spec. It is filed in
Your steps on sk-xr6.

## Flows

### A build through the factory (skills, phase 1)

```mermaid
sequenceDiagram
    actor Ryan
    participant Docket
    participant Foreman as Coordinator (foreman)
    participant Factory as Shared factory
    participant Launcher as launch.py
    participant Herdr
    participant Builder

    Ryan->>Docket: Go on ticket (gate: Go)
    Foreman->>Factory: read blueprint, worker files, x-house rules
    Foreman->>Docket: stage select, then prepare (log entries)
    Foreman->>Launcher: launch ticket
    Launcher->>Factory: builder harness and model (worker file, unless --model)
    Launcher->>Herdr: hc run in the build's own space, guard installed
    Foreman->>Docket: stage build (log)
    Builder-->>Foreman: report message and file
    Foreman->>Docket: stage review (log)
    alt findings
        Foreman->>Docket: stage correct (log)
        Foreman->>Builder: next round brief
    else passes
        Foreman->>Docket: stage publish, merge-approval (log)
        Ryan->>Docket: Approve at head (gate: Approve)
        Foreman->>Docket: stage integrate, close-out (log)
        Foreman->>Docket: records pull request with the stage log
    end
```

### Failure path: usage limit mid-build

```mermaid
sequenceDiagram
    participant Foreman as Coordinator (foreman)
    participant Launcher as launch.py
    participant Factory as Shared factory
    participant Docket
    participant Builder

    Builder-->>Foreman: provider usage limit
    Foreman->>Launcher: fallback ticket
    Launcher->>Factory: next unlimited entry in the x-house fallback list
    Launcher->>Builder: switch model, or resume on the next harness
    Foreman->>Docket: event "fallback" in the stage log (stage unchanged)
```

### Failure path: off-graph step

The foreman takes a step the blueprint has no edge for, for example publishing before review. The
stage record command writes it with `off-graph` and the reason. The phase-1 done bar (decision 6)
counts it; nothing refuses it until phase 2.

## UI

Skipped: the spec changes no page. Docket's window already shows a ticket's `stage`; this spec only
starts setting it.
