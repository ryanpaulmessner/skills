# Design pack: Factory runner, the Elixir foreman (phase 2)

Spec: `docs/specs/factory-runner.md` · Ticket: sk-xr6.7 · Drawn at: skills 7cd1a9c · Legend: green
(teal) = added, amber = changed, red = removed

## Data

The runner keeps no database (spec decision 8). Its data is records that already exist, plus marked
additions. No table or column changes. This part shows the records the runner reads and writes.

From: `skills/dispatch/scripts/loop_record.py` (`record_stage`, `record_event`), `docket help doc path`
and `factory/factory.yaml`, at 7cd1a9c.

```mermaid
erDiagram
  TICKET ||--o{ LOOP_RECORD : "builds/<ticket>/loop.md"
  LOOP_RECORD ||--o{ STAGE_ENTRY : "- Stage log: lines"
  LOOP_RECORD ||--o{ RUNNER_LINE : "+ - Runner: lines"
  TICKET ||--o{ REVIEW_DOC : "builds/<ticket>/review[-rN].md"
  TICKET ||--o| DOCKET_HOLD : "docket hold"
  TICKET ||--o{ DOCKET_QUESTION : "owner questions"
  TICKET ||--o{ HERDR_TERMINAL : "label ticket=<id>"
  FACTORY ||--o{ WORKER_FILE : "workers/<name>/worker.md"
  FACTORY ||--o{ RUNNER_ROW : "+ x-runner rows"
  REPO_IMPORT ||--|| FACTORY : "imports house"

  STAGE_ENTRY {
    text at
    text kind "stage or event"
    text from_to "stage: from, to, graph"
    text event "event: fallback, recovery, hold, needs-coordinator"
    text cause "+ hold and recovery: cause"
    text state "+ hold: runner state"
    text fact "+ hold: event and source"
    text recovery "+ hold: recovery agent address"
    text outcome "+ recovery: resume, owner or abandon, with resume_at"
    text reason
    text evidence
    text foreman "runner or coordinator address"
  }
  RUNNER_LINE {
    text kind "+ watch, agent or result"
    text watch "+ entry_at, from, coordinator_to, runner_to, agree, facts, factory_digest"
    text agent "+ worker, harness, model, terminal, round, head, inputs"
    text result "+ worker, path, outcome"
  }
  REVIEW_DOC {
    text verdict "+ front matter: pass, findings or sent-back"
    text head "+ full SHA reviewed"
    text findings "+ severity, axis, where, what, fix"
    text reviewer "+ worker, harness, model, terminal"
  }
  HERDR_TERMINAL {
    text labels "ticket, + runner.worker, + runner.round"
  }
  WORKER_FILE {
    text harness "type, model, + reasoningLevel"
    text name "+ reviewer, briefer, writer, answerer, recovery, follow-up, presenter"
  }
  RUNNER_ROW {
    text row "+ from, event, guard, to, effects"
    text holds "+ per stage: runner states it holds"
  }
  REPO_IMPORT {
    text differences "x-house notes by stage"
    text mode "+ x-house.runner watch or drive, missing means watch"
  }
```

| Change | What it does | Reversible | Backfill | Rows affected |
| --- | --- | --- | --- | --- |
| `loop.md` + `- Runner:` lines | Watch, agent and result facts, appended under the loop lock | yes: the lines are ignored by today's parser (`parse_stage_log` reads only `- Stage log:`) | none | 0 today |
| Stage-log `hold` event + `cause`, `state`, `fact`, `recovery` | Says why a build stopped and who is recovering it | yes: extra keys | none. Old holds read as cause `unknown` | 0 holds in 687 rows |
| Stage-log `recovery` event + `cause`, `outcome`, `resume_at` | Says how a hold ended | yes | none. The one existing recovery reads as outcome `unknown` | 1 row (docket) |
| Review document front matter | The fixed-shape verdict | yes | none. Earlier review documents have no front matter, and the runner never reads them | none read |
| `factory.yaml` + `x-runner` | Runner states per stage and rows | yes | none | n/a |
| 7 new worker files | Harness, model and reasoning level per agent job | yes | none | n/a |
| Repo import + `x-house.runner` | Mode per repo, changed by a PR the owner Approves (spec decision 35). A missing key means `watch` | yes | none | n/a |

Example lines (proposed shapes; key names beyond those listed are left to the builder):

```text
- Stage log: {"at": "…Z", "kind": "event", "event": "hold", "stage": "review", "cause": "missing-rule", "state": "reviewing", "fact": "pr_closed (world)", "recovery": "t9a", "reason": "PR closed without merge", "evidence": "gh pr view 240 --json state", "foreman": "t2r"}
- Runner: {"at": "…Z", "kind": "watch", "entry_at": "…Z", "from": "review", "coordinator_to": "publish", "runner_to": "publish", "agree": true, "facts": ["verdict pass", "visible false"], "runner_version": "0.1.0", "factory_digest": "…"}
- Runner: {"at": "…Z", "kind": "agent", "worker": "reviewer", "harness": "pi", "model": "…", "terminal": "t9b", "round": 2, "head": "…", "inputs": ["builds/sk-x/report-r2.md", "builds/sk-x/gates.json"]}
```

## State

Two machines are added: the per-build machine and the per-repo machine. Neither replaces a machine in
code. Today the stage order lives in `factory.yaml`, and the scripts map each procedure to the stages
it logs.

### Now: the factory blueprint

From: `factory/factory.yaml` `blueprint.stages[*].to`, read with `scripts/check_factory.py` at 7cd1a9c.
Labels are shortened from each edge's `when`.

```mermaid
stateDiagram-v2
    [*] --> select: "gate: Go"
    select --> prepare
    prepare --> design: "visible change needs a design round"
    prepare --> build: "no visible change, or already approved"
    design --> build: "owner picks an option (gate: design question)"
    design --> design: "owner asks for another round"
    build --> review
    review --> correct: "critical or important findings"
    review --> build: "sent back: failed checks or conflicts"
    review --> try_it: "passes, visible change"
    review --> publish: "passes, no visible change"
    correct --> review
    try_it --> build: "recording fails or the owner finds a problem"
    try_it --> publish: "owner accepts, or the trial rides on the PR"
    publish --> merge_approval: "gates pass, PR posted at head"
    publish --> review: "findings before the PR is posted"
    merge_approval --> integrate: "owner approves this head (gate: Approve)"
    merge_approval --> review: "PR head changed"
    integrate --> review: "merge fails or sent back after approval"
    integrate --> close_out: "merge verified"
    close_out --> [*]
```

Worker on each stage today: `coordinator` for select, prepare, review, try-it, publish,
merge-approval, integrate and close-out; `builder` for design, build and correct. Abandon to `end`
from any stage is `x-house.abandon`.

### Now: which procedure logs which stages

From: `FACTORY_STEPS` in `skills/dispatch/scripts/launch.py` at 7cd1a9c (the rows the runner calls as
effects). Review is logged lazily, which is phase-1 gap 2.

| Procedure | From stage | Logs |
| --- | --- | --- |
| prepare | any | select, prepare |
| launch | prepare or design | build |
| launch design round | prepare or design | design |
| round | build or correct | review, correct |
| round | try-it | build |
| publish | build or correct | review, publish |
| publish visible | build or correct | review, try-it, publish |
| published | publish | merge-approval |
| approved | merge-approval | integrate |
| merged | integrate | close-out |
| retired | close-out | end |

The runner logs review, try-it and publish itself when it enters them (spec rows 13, 17, 18, 21, 26,
28, 30). The scripts then find the stage already set and log nothing twice. `FACTORY_STEPS` is keyed
by the last logged stage, and a pair it lacks logs nothing: `publish` from publish logs nothing, and
`published` then logs merge-approval. One row has no procedure today. A sent-back round (spec row 20)
must log review → build, but `round` from review logs correct. That is spec decision 7's fifth script
addition.

### Proposed: the per-build machine

From: the TLC run of the model below (`Runner.tla`), drawn by factory stage. Every runner state is
drawn as the stage that holds it (spec decision 20), so the chart is the blueprint as the runner walks
it. Every node is new (teal) as a runner state. No blueprint edge is added, changed or removed.

```mermaid
---
title: "Runner: one build, by factory stage"
---
stateDiagram-v2
  s0: Waiting for Go
  s1: prepare
  s2: end
  s3: build
  s4: design
  s5: review
  s6: correct
  s7: publish
  s8: merge-approval
  s9: integrate
  s10: try-it
  s11: close-out
  [*] --> s0
  s0 --> s1: runner selects (Go, slot free)
  s1 --> s3: build starts
  s1 --> s4: build starts
  s3 --> s5: build reports
  s5 --> s3: reviewer: sent back
  s5 --> s6: reviewer: findings
  s5 --> s7: reviewer: pass
  s6 --> s5: fix round reports
  s7 --> s8: PR open at head
  s7 --> s5: a gate fails or the base conflicts
  s8 --> s5: PR head changes
  s4 --> s3: real build starts
  s8 --> s9: Approve at this head seen
  s5 --> s10: reviewer: pass
  s9 --> s5: merge fails after regate
  s9 --> s11: merge verified
  s10 --> s3: recording fails
  s10 --> s7: preview and recording ready
  s11 --> s2: retired, tickets closed
  classDef added fill:#1f4d2e,stroke:#4ade80,color:#e5ffe9
  class s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11 added
```

The chart hides some steps:
- The owner's abandon to `end` from every stage. The model has it, and the rules are checked with it.
- Steps that stay in one stage: a hold and its recovery, a build question and its answer, the
  mockup review, the owner's pick and revise inside design, and the owner pressing Approve. "build
  starts" appears twice from prepare: it goes to design when the change is visible and not yet picked,
  and to build otherwise.

Events added: every row in spec decision 20. Guards:
- Go, slot free, unclaimed, and the live blueprint digest equals the compiled one (row 1, spec
  decision 34). The model leaves out the digest guard: it can only stop a select, never add a step,
  so the rules below hold with it;
- visible and picked (rows 3, 4, 17, 18);
- Approve names the current head (row 27);
- regate result (rows 29, 30);
- `clear` on every runner-sourced row: repo driving, not parked, no live repo coordinator, no owner
  hold.

What fires them:
- owner events: docket (Go, design pick, Approve, hold, abandon);
- agent events: a result file read when Herdr reports the agent's turn ended;
- world events: build messages, docket records, GitHub through the scripts;
- runner events: a script's exit code and JSON.

Rules checked (TLC, `Runner.cfg`: 1,046 distinct states, 2,888 steps, at most 3 heads). All hold:

| Rule | Owner's words | Holds | Mutant that breaks it |
| --- | --- | --- | --- |
| `NoBuildWithoutGo` | No build leaves waiting without Go. | yes | select without the Go guard: 1 step |
| `StepsFollowBlueprint` | Every step follows a blueprint edge; a hold or a question stays in its stage. | yes | report goes straight to publish: 5 steps |
| `MergeOnlyApprovedHead` | Nothing merges unless the owner's Approve names the current head. | yes | merge without the Approve guard: 9 steps |
| `PublishOnlyReviewedHead` | Nothing is published unless the reviewer passed the current head. | yes | a head change at merge-approval kept without review: 9 steps |
| `VisibleDesignFirst` | A visible change is picked in design before build. | yes | launch ignores the pick: 4 steps |
| `VisibleTriedBeforePublish` | A visible change is tried at the current head before publish. | yes | pass always goes to publish: 11 steps |
| `NoDeadlock` | (TLC) every state has a step. | yes | |

Shortest path of the Approve mutant, as the report numbers it:
0. Waiting for Go.
1. The owner gives Go.
2. The runner selects.
3. The briefer writes the fills.
4. The build starts.
5. The build reports.
6. The reviewer passes it.
7. The writer drafts the PR body.
8. The PR is open at head.
9. "Approve at this head seen" fires with no Approve, and the build is in integrate.

Not in the model, and covered by unit tests:
- a held build takes no step but recovery, owner release or abandon;
- one writer per worktree;
- the `clear` guard (it is modelled in the per-repo machine);
- timeouts, as hold causes.

The model also abstracts agent work to its result, and does not model the base merge inside publish.

Formal check: recommended. The machine guards merges to protected branches, so it guards what the
owner approves. Property: no path reaches integrate unless the last Approve names the current head,
checked against the generated table, not this hand model (spec decision 15, acceptance check 3).
`create-formal-verification-skill` can keep it checked against the code; skills' repo-local
`verify-factory-stage-log` is the precedent.

### Proposed: the per-repo machine

From: the TLC run of `Repo.tla` below. All three states are new.

```mermaid
---
title: "Runner: one tracked repo"
---
stateDiagram-v2
  s0: Watching (records only)
  s1: Paused (docket park)
  s2: Driving builds
  [*] --> s0
  s0 --> s1: runner sees the park
  s0 --> s2: runner sees drive mode, no repo coordinator, not parked
  s1 --> s0: runner sees the unpark
  s2 --> s0: runner sees a repo coordinator or watch mode
  s2 --> s1: runner sees the park
  s1 --> s2: runner sees drive mode, no repo coordinator, not parked
  classDef added fill:#1f4d2e,stroke:#4ade80,color:#e5ffe9
  class s0,s1,s2 added
```

The chart hides the owner's and a coordinator's changes (they change no chart state until the runner
reads them), claimed build steps and watch lines. "The owner sets drive" or "watch" is a merged pull
request that changes the repo's `x-house.runner` key, and the runner rereads it on every poll (spec
decision 35). The model starts in `watch`, which is what a missing key means. So the owner's answer
changes no state, event or rule, and the TLC run stands.

Rules checked (TLC, `Repo.cfg`: 40 states). All hold:
- `DriveOnlyWhenClear`: the runner takes a build step only when the repo is set to drive, is not
  parked, and has no live repo coordinator;
- `NoStepOutsideDriving`: a watching or paused repo gets no build step;
- `NoDeadlock`.

The mutant drops the fresh read before a step (it trusts the cached state). It breaks
`DriveOnlyWhenClear` in 5 steps:
1. The repo coordinator ends.
2. The owner sets drive (a pull request to the mode key is merged).
3. The runner reads the records and drives.
4. The owner sets watch again (the change is merged).
5. The runner takes a step.

That is why every claimed row has the `clear` guard.

### Model files and rerun

The fork's model files were lost because they lived only in a scratch folder. This pack keeps them in
full (Appendix). To rerun, copy each block into a scratch folder and run:

```sh
~/dev/utils/skills/skills/statechart/scripts/statechart Runner.tla --config Runner.cfg --view view.ts --out out
# chart: set MaxHead == 2 and use Chart.cfg (Runner.cfg plus "VIEW ChartView") to fit the 500-state budget
~/dev/utils/skills/skills/statechart/scripts/statechart Repo.tla --config Repo.cfg --view repo-view.ts --out repo-out
```

## Flows

### A skills build driven by the runner (phase S)

```mermaid
sequenceDiagram
    actor Owner
    participant Docket
    participant Runner
    participant Scripts as Dispatch scripts
    participant Herdr
    participant Agents as Briefer, reviewer, writer
    participant Builder

    Owner->>Docket: Go on the ticket (gate: Go)
    Docket-->>Runner: notice line, or the next poll
    Runner->>Docket: read ready --go, capacity, park, coordinator
    Runner->>Scripts: launch.py prepare (Build: go_ready, logs select, prepare)
    Runner->>Herdr: launch.py worker briefer, packet
    Agents-->>Runner: fills file (Build: brief_written)
    Runner->>Scripts: launch.py fill, start (logs build)
    Scripts->>Herdr: hc run builder in its own space
    Runner->>Herdr: confirm start within 60 s (Build: started)
    Builder-->>Runner: report message and file (Build: reported)
    Runner->>Scripts: loop_record.py stage review
    Runner->>Herdr: start reviewer, packet with diff and gates
    Agents-->>Runner: review document with verdict (Build: verdict)
    alt findings
        Runner->>Scripts: launch.py round (logs correct)
    else pass, no visible change
        Runner->>Scripts: loop_record.py stage publish
        Runner->>Herdr: start writer for pr.md
        Runner->>Scripts: closeout.py publish with the brief's gates (logs merge-approval)
        Owner->>Docket: Approve at head (gate: Approve)
        Runner->>Scripts: closeout.py approved (logs integrate)
        Runner->>Runner: house hooks check the printed gh pr merge
        Runner->>Scripts: run the merge, sync-main.py, closeout.py install
        Runner->>Herdr: start writer for the evidence, then follow-up
        Runner->>Scripts: closeout.py retire --close (logs close-out, end)
    end
```

### A build question (Q9)

```mermaid
sequenceDiagram
    actor Owner
    participant Builder
    participant Runner
    participant Answerer
    participant Docket

    Builder->>Runner: [ticket question] text (Build: question, to asked)
    Runner->>Answerer: start, packet: question, brief, ticket, spec paths
    alt the brief, spec or records settle it
        Answerer-->>Runner: answer with citation (Build: answered)
        Runner->>Builder: hc send answer
    else not settled
        Answerer->>Docket: ask.py question on the ticket
        Answerer-->>Runner: filed question ID
        Owner->>Docket: answers
        Docket-->>Runner: answered notice, or the next poll (Build: owner_answered)
        Runner->>Builder: hc send the owner's answer
    end
```

### Failure path: a fact with no row

```mermaid
sequenceDiagram
    participant World as GitHub or docket
    participant Runner
    participant Scripts as loop_record.py
    participant Docket
    participant Recovery

    World-->>Runner: PR closed without merge while awaiting Approve
    Runner->>Runner: step returns invalid, no row
    Runner->>Scripts: event hold, cause missing-rule, state, fact (Build: to held)
    Runner->>Docket: docket hold with the cause
    Runner->>Recovery: start, packet: loop.md, hold record, last screen as evidence
    alt resume on an edge
        Recovery-->>Runner: outcome resume, resume_at reviewing
        Runner->>Docket: docket release
        Runner->>Scripts: event recovery, then stage review
    else needs the owner
        Recovery->>Docket: question or step on the ticket
        Recovery-->>Runner: outcome owner
    end
```

### Failure path: a merge the guard refuses

```mermaid
sequenceDiagram
    participant Runner
    participant Scripts as closeout.py
    participant Hooks as house hooks
    participant GitHub

    Runner->>Scripts: approved ticket
    Scripts-->>Runner: pinned gh pr merge line
    Runner->>Hooks: check the command (merge-approval.py and the rest)
    alt refused or a hook cannot run
        Hooks-->>Runner: refusal
        Runner->>Runner: hold, cause missing-rule, nothing run
    else allowed
        Runner->>GitHub: gh pr merge --match-head-commit
    end
```

### Watching a coordinator (phase W)

```mermaid
sequenceDiagram
    participant Coordinator
    participant Loop as loop.md
    participant Runner
    participant Docket

    Coordinator->>Loop: stage log entry, from review to publish
    Runner->>Loop: read new entries on poll
    Runner->>Runner: replay to the state before the entry, read facts at that time
    Runner->>Runner: step with the input the entry implies (verdict pass)
    Runner->>Loop: Runner watch line, runner_to, agree
    alt disagree, or no row
        Runner->>Docket: docket new from the template, reset the count of 5
    end
```

### Restart

```mermaid
sequenceDiagram
    participant Runner
    participant Docket
    participant Loop as loop.md files
    participant Herdr

    Runner->>Docket: repos, park, coordinators, ready --go, holds, pulls
    Runner->>Loop: replay stage logs and Runner lines per open build
    Runner->>Herdr: hc ls by ticket and runner.worker labels
    alt records agree
        Runner->>Runner: resume each build in its state, no duplicate agent
    else records disagree
        Runner->>Loop: hold, cause rebuild
    end
```

## UI

Skipped: the spec changes no page. The docket window is unchanged (Q8). The runner's terminal lines
are plain text, with their shape in spec decision 16.

## Appendix: model files

`Runner.tla`:

```tla
---- MODULE Runner ----
\* One build under the phase-2 runner (docs/specs/factory-runner.md, state table).
\* Agent work is abstracted to its result event; owner gates are owner actions.
EXTENDS Integers

VARIABLES st, ret, visible, go, head, reviewed, tried, picked, approved, merged, prevStage

vars == <<st, ret, visible, go, head, reviewed, tried, picked, approved, merged, prevStage>>

MaxHead == 3

StageMap == [waiting |-> "start", briefing |-> "prepare", launching |-> "prepare",
  designing |-> "design", design_review |-> "design", design_pick |-> "design", rebriefing |-> "design", relaunching |-> "design",
  building |-> "build", reviewing |-> "review", correcting |-> "correct", trying |-> "try-it",
  writing_pr |-> "publish", publishing |-> "publish", awaiting_approve |-> "merge-approval",
  merging |-> "integrate", closing |-> "close-out", done |-> "end", abandoned |-> "end"]

BaseStage(s) == IF s \in DOMAIN StageMap THEN StageMap[s] ELSE "none"

\* A hold or an open build question is an event inside the stage it interrupts.
StageOf(s, r) == IF s \in {"held", "asked"} THEN BaseStage(r) ELSE BaseStage(s)

\* factory/factory.yaml blueprint edges, plus abandon to end from any stage but start.
Edges == {
  <<"start", "select">>, <<"select", "prepare">>,
  <<"prepare", "design">>, <<"prepare", "build">>,
  <<"design", "build">>, <<"design", "design">>,
  <<"build", "review">>,
  <<"review", "correct">>, <<"review", "build">>, <<"review", "try-it">>, <<"review", "publish">>,
  <<"correct", "review">>,
  <<"try-it", "build">>, <<"try-it", "publish">>,
  <<"publish", "merge-approval">>, <<"publish", "review">>,
  <<"merge-approval", "integrate">>, <<"merge-approval", "review">>,
  <<"integrate", "review">>, <<"integrate", "close-out">>,
  <<"close-out", "end">> }

Live == {"briefing", "launching", "designing", "design_review", "design_pick", "rebriefing", "relaunching",
         "building", "reviewing", "correcting", "trying", "writing_pr", "publishing",
         "awaiting_approve", "merging", "closing"}
BuildOn == {"building", "reviewing", "correcting", "trying", "writing_pr", "publishing",
            "awaiting_approve", "merging", "closing", "done"}
PublishOn == {"writing_pr", "publishing", "awaiting_approve", "merging", "closing", "done"}

Eff(s) == IF s \in {"held", "asked"} THEN ret ELSE s

Init ==
  /\ st = "waiting" /\ ret = "none" /\ visible \in BOOLEAN /\ go = FALSE
  /\ head = 0 /\ reviewed = -1 /\ tried = -1 /\ picked = FALSE
  /\ approved = -1 /\ merged = FALSE /\ prevStage = "start"

Move(to) ==
  /\ st' = to
  /\ prevStage' = StageOf(st, ret)

\* --- owner ---
OwnerGo == ~go /\ go' = TRUE /\ UNCHANGED <<st, ret, visible, head, reviewed, tried, picked, approved, merged, prevStage>>
OwnerApproves == st = "awaiting_approve" /\ approved # head /\ approved' = head
  /\ UNCHANGED <<st, ret, visible, go, head, reviewed, tried, picked, merged, prevStage>>
OwnerPicks == st = "design_pick" /\ Move("rebriefing") /\ picked' = TRUE
  /\ UNCHANGED <<ret, visible, go, head, reviewed, tried, approved, merged>>
OwnerRevises == st = "design_pick" /\ Move("designing")
  /\ UNCHANGED <<ret, visible, go, head, reviewed, tried, picked, approved, merged>>
OwnerAbandons == (st \in Live \/ st \in {"held", "asked"}) /\ Move("abandoned") /\ ret' = "none"
  /\ UNCHANGED <<visible, go, head, reviewed, tried, picked, approved, merged>>

\* --- runner rows (claimed) and agent or world results (observed) ---
Same == <<ret, visible, go, head, reviewed, tried, picked, approved, merged>>

Select == st = "waiting" /\ go /\ st' = "briefing" /\ prevStage' = "select"
  /\ UNCHANGED Same
Briefed == st = "briefing" /\ Move("launching") /\ UNCHANGED Same
Started == st = "launching" /\ Move(IF visible /\ ~picked THEN "designing" ELSE "building") /\ UNCHANGED Same
DesignReported == st = "designing" /\ Move("design_review") /\ UNCHANGED Same
MockupsPass == st = "design_review" /\ Move("design_pick") /\ UNCHANGED Same
MockupsFindings == st = "design_review" /\ Move("designing") /\ UNCHANGED Same
Rebriefed == st = "rebriefing" /\ Move("relaunching") /\ UNCHANGED Same
Relaunched == st = "relaunching" /\ Move("building") /\ UNCHANGED Same
BuildReports == st = "building" /\ head < MaxHead /\ Move("reviewing") /\ head' = head + 1
  /\ UNCHANGED <<ret, visible, go, reviewed, tried, picked, approved, merged>>
BuildAsks == st \in {"designing", "building", "correcting"} /\ Move("asked") /\ ret' = st
  /\ UNCHANGED <<visible, go, head, reviewed, tried, picked, approved, merged>>
QuestionAnswered == st = "asked" /\ Move(ret) /\ ret' = "none"
  /\ UNCHANGED <<visible, go, head, reviewed, tried, picked, approved, merged>>
ReviewPasses == st = "reviewing" /\ Move(IF visible THEN "trying" ELSE "writing_pr") /\ reviewed' = head
  /\ UNCHANGED <<ret, visible, go, head, tried, picked, approved, merged>>
ReviewFindings == st = "reviewing" /\ Move("correcting") /\ UNCHANGED Same
ReviewSendsBack == st = "reviewing" /\ Move("building") /\ UNCHANGED Same
FixReported == st = "correcting" /\ head < MaxHead /\ Move("reviewing") /\ head' = head + 1
  /\ UNCHANGED <<ret, visible, go, reviewed, tried, picked, approved, merged>>
TryReady == st = "trying" /\ Move("writing_pr") /\ tried' = head
  /\ UNCHANGED <<ret, visible, go, head, reviewed, picked, approved, merged>>
TryFails == st = "trying" /\ Move("building") /\ UNCHANGED Same
PrWritten == st = "writing_pr" /\ Move("publishing") /\ UNCHANGED Same
Published == st = "publishing" /\ Move("awaiting_approve") /\ UNCHANGED Same
PublishFails == st = "publishing" /\ Move("reviewing") /\ UNCHANGED Same
HeadMoves == st = "awaiting_approve" /\ head < MaxHead /\ Move("reviewing") /\ head' = head + 1
  /\ UNCHANGED <<ret, visible, go, reviewed, tried, picked, approved, merged>>
ApproveSeen == st = "awaiting_approve" /\ approved = head /\ Move("merging") /\ UNCHANGED Same
MergeVerified == st = "merging" /\ Move("closing") /\ merged' = TRUE
  /\ UNCHANGED <<ret, visible, go, head, reviewed, tried, picked, approved>>
MergeFails == st = "merging" /\ Move("reviewing") /\ UNCHANGED Same
Retired == st = "closing" /\ Move("done") /\ UNCHANGED Same

\* No row for what happened, a timeout, a failed start or a result unknown: hold and start recovery.
Hold == st \in Live \cup {"asked"} /\ Move("held") /\ ret' = Eff(st)
  /\ UNCHANGED <<visible, go, head, reviewed, tried, picked, approved, merged>>
Recovered == st = "held" /\ Move(ret) /\ ret' = "none"
  /\ UNCHANGED <<visible, go, head, reviewed, tried, picked, approved, merged>>

Ended == st \in {"done", "abandoned"} /\ UNCHANGED vars

Next ==
  \/ OwnerGo \/ OwnerApproves \/ OwnerPicks \/ OwnerRevises \/ OwnerAbandons
  \/ Select \/ Briefed \/ Started \/ DesignReported \/ MockupsPass \/ MockupsFindings \/ Rebriefed \/ Relaunched
  \/ BuildReports \/ BuildAsks \/ QuestionAnswered
  \/ ReviewPasses \/ ReviewFindings \/ ReviewSendsBack \/ FixReported
  \/ TryReady \/ TryFails \/ PrWritten \/ Published \/ PublishFails
  \/ HeadMoves \/ ApproveSeen \/ MergeVerified \/ MergeFails \/ Retired
  \/ Hold \/ Recovered \/ Ended

Spec == Init /\ [][Next]_vars

\* Chart run only: fold the history variable so the chart fits its budget.
ChartView == <<st, ret, visible, go, head, reviewed, tried, picked, approved, merged>>

\* --- rules (spec state table rules 1 to 6) ---
NoBuildWithoutGo == st # "waiting" => go
StepsFollowBlueprint ==
  LET now == StageOf(st, ret) IN
    \/ now = prevStage
    \/ <<prevStage, now>> \in Edges
    \/ (now = "end" /\ prevStage # "start")
MergeOnlyApprovedHead == (st = "merging" \/ merged) => approved = head
PublishOnlyReviewedHead == Eff(st) \in PublishOn => reviewed = head
VisibleDesignFirst == (visible /\ Eff(st) \in BuildOn) => picked
VisibleTriedBeforePublish == (visible /\ Eff(st) \in PublishOn) => tried = head
====
```

`Runner.cfg` (`Chart.cfg` adds the line `VIEW ChartView`):

```text
SPECIFICATION Spec
INVARIANT NoBuildWithoutGo
INVARIANT StepsFollowBlueprint
INVARIANT MergeOnlyApprovedHead
INVARIANT PublishOnlyReviewedHead
INVARIANT VisibleDesignFirst
INVARIANT VisibleTriedBeforePublish
```

`view.ts`:

```ts
// Stage-level chart of the runner's per-build machine: each runner state drawn as its factory stage.
const base: Record<string, string> = {
  waiting: "Waiting for Go",
  briefing: "prepare", launching: "prepare",
  designing: "design", design_review: "design", design_pick: "design", rebriefing: "design", relaunching: "design",
  building: "build", reviewing: "review", correcting: "correct", trying: "try-it",
  writing_pr: "publish", publishing: "publish", awaiting_approve: "merge-approval",
  merging: "integrate", closing: "close-out", done: "end", abandoned: "end",
};
export const title = "Runner: one build, by factory stage";
export const state = (v: any) => {
  const s = v.st === "held" || v.st === "asked" ? v.ret : v.st;
  return base[s] ?? s;
};
export const group = (v: any) => (v.st === "held" ? "held" : v.st === "asked" ? "asked" : "running");
export const colors = { held: "orange", asked: "yellow", running: "teal" };
export const step = (action: string, from: any, to: any) => {
  const labels: Record<string, string> = {
    OwnerGo: "owner gives Go", Select: "runner selects (Go, slot free)",
    Briefed: "briefer writes the fills", Started: "build starts",
    DesignReported: "mockups reported", MockupsPass: "reviewer passes the mockups; design question filed",
    MockupsFindings: "reviewer sends the mockups back", OwnerPicks: "owner picks an option",
    OwnerRevises: "owner asks for another round", Rebriefed: "briefer writes the real build's fills",
    Relaunched: "real build starts", BuildReports: "build reports",
    ReviewPasses: "reviewer: pass", ReviewFindings: "reviewer: findings", ReviewSendsBack: "reviewer: sent back",
    FixReported: "fix round reports", TryReady: "preview and recording ready", TryFails: "recording fails",
    PrWritten: "writer drafts the PR body", Published: "PR open at head",
    PublishFails: "a gate fails or the base conflicts", OwnerApproves: "owner presses Approve",
    HeadMoves: "PR head changes", ApproveSeen: "Approve at this head seen",
    MergeVerified: "merge verified", MergeFails: "merge fails after regate",
    Retired: "retired, tickets closed", Hold: "no rule, timeout or unknown result: hold",
    Recovered: "recovery agent resumes", BuildAsks: "build asks a question", QuestionAnswered: "question answered",
  };
  if (action === "OwnerAbandons") return null;
  return labels[action] ?? action;
};
```

`Repo.tla`:

```tla
---- MODULE Repo ----
\* One tracked repo under the runner: its mode (docs/specs/factory-runner.md, repo table).
\* The world (owner, a hand-started coordinator) changes at any time; the runner sees it on its
\* next read. A claimed step re-reads park, mode and coordinator first.
EXTENDS Naturals

VARIABLES st, mode, parked, coord, stepped

vars == <<st, mode, parked, coord, stepped>>

Init == st = "watching" /\ mode = "watch" /\ parked = FALSE /\ coord = TRUE /\ stepped = "none"

\* --- world ---
OwnerSetsDrive == mode = "watch" /\ mode' = "drive" /\ UNCHANGED <<st, parked, coord, stepped>>
OwnerSetsWatch == mode = "drive" /\ mode' = "watch" /\ UNCHANGED <<st, parked, coord, stepped>>
OwnerParks == ~parked /\ parked' = TRUE /\ UNCHANGED <<st, mode, coord, stepped>>
OwnerUnparks == parked /\ parked' = FALSE /\ UNCHANGED <<st, mode, coord, stepped>>
CoordinatorStarts == ~coord /\ coord' = TRUE /\ UNCHANGED <<st, mode, parked, stepped>>
CoordinatorEnds == coord /\ coord' = FALSE /\ UNCHANGED <<st, mode, parked, stepped>>

\* --- runner: read the records, then settle the repo state ---
Target == IF parked THEN "paused"
          ELSE IF coord \/ mode = "watch" THEN "watching"
          ELSE "driving"
Reconcile == st # Target /\ st' = Target /\ stepped' = "none" /\ UNCHANGED <<mode, parked, coord>>

\* A claimed build step: only from driving, and only after a fresh read agrees.
ClaimedStep == st = "driving" /\ Target = "driving"
  /\ stepped' = (IF mode = "drive" /\ ~parked /\ ~coord THEN "drive" ELSE "drive-unsafe")
  /\ UNCHANGED <<st, mode, parked, coord>>
\* A watch record: written only while watching.
WatchRecord == st = "watching" /\ stepped' = "watch" /\ UNCHANGED <<st, mode, parked, coord>>

Next == OwnerSetsDrive \/ OwnerSetsWatch \/ OwnerParks \/ OwnerUnparks
     \/ CoordinatorStarts \/ CoordinatorEnds \/ Reconcile \/ ClaimedStep \/ WatchRecord

Spec == Init /\ [][Next]_vars

\* The runner drives only a repo set to drive, not parked, with no live repo coordinator.
DriveOnlyWhenClear == stepped # "drive-unsafe"
\* Paused and watching repos get no claimed step.
NoStepOutsideDriving == stepped = "drive" => st = "driving"
====
```

`Repo.cfg`:

```text
SPECIFICATION Spec
INVARIANT DriveOnlyWhenClear
INVARIANT NoStepOutsideDriving
```

`repo-view.ts`:

```ts
export const title = "Runner: one tracked repo";
export const state = (v: any) =>
  ({ watching: "Watching (records only)", driving: "Driving builds", paused: "Paused (docket park)" } as any)[v.st];
export const step = (a: string, from: any, to: any) => {
  if (a !== "Reconcile") return null;
  if (to.st === "paused") return "runner sees the park";
  if (to.st === "driving") return "runner sees drive mode, no repo coordinator, not parked";
  if (from.st === "paused") return "runner sees the unpark";
  return "runner sees a repo coordinator or watch mode";
};
```
