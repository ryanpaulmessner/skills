# Factory runner: the Elixir foreman (phase 2)

Status: draft for owner approval, 2026-12-19. Ticket: sk-xr6.7 (epic sk-xr6). Pack:
`docs/specs/factory-runner.design.md`. Extends `docs/specs/factory.md` (phase 1). Interview: Q1 to Q10 on
sk-xr6.7, answered by the owner in docket. No build tickets are filed until the owner approves this spec.

Marks: **(owner, question ID)** is an owner answer; **(agent call)** is the spec writer's choice, with its
reason. The draft's six open product choices were answered by the owner and are decisions 34 to 39.

## Goal

A deterministic runner, written in Elixir, drives every build from Go to close-out on the shared factory
(`factory/factory.yaml`). It takes each mechanical step itself and starts a fresh agent for each judgment
or writing job. The owner keeps the three gates (Go, design pick, Approve). Coordinators stay only as the
by-hand fallback.

## Why

In phase 1 the coordinators followed the factory as the foreman. The stage logs show the routine paths
are routine: no off-graph step in any build. What is left of a coordinator's job is mostly bookkeeping a
program does more reliably, and a long session that must remember the flow was the phase-1 complaint
(Q2). Success, in the owner's terms: builds move without a standing chat session. Each judgment comes
from a fresh agent with a fixed-shape answer. Anything the factory has no rule for stops that one build
with a hold that names the cause. A model change is a one-line edit in a worker file. The owner sees the
runner in one Herdr terminal and stops it with the controls that already stop coordinators.

## Evidence from phase 1

From the closing note on sk-xr6.7 (`loop_record.py tally` and the stage logs, 2026-12-19):

| Repo | Builds with a stage log | Whole flow (select to close-out) | Off-graph steps | Last 5 clean |
| --- | --- | --- | --- | --- |
| skills | 20 | 13 | 0 | yes |
| docket | 22 | 12 | 0 | yes |

Gaps the runner must not build on:

1. **No events logged.** 0 event rows in 275. Recovery, fallback, holds and needs-coordinator were
   never recorded, so nothing shows how often they happen or what a rule for them would be.
2. **Review time not measured.** Build → review and review → publish share a timestamp: the scripts
   log review lazily, at the next procedure. The stage log cannot say how long review takes.
3. **42 starts against 24 ends.** They are not sorted into builds in flight and builds abandoned.
4. **Try-it never taken** in the logged builds.

Recount when this draft was written (2026-12-19). This is a read-only parse of every `loop.md` in the
two main checkouts, including local records not yet published, so it is newer than the note:

| Repo | Builds | Rows | Starts / ends | Review exits in the same second as review entry | Events |
| --- | --- | --- | --- | --- | --- |
| skills | 41 | 324 | 41 / 32 | 33 of 38 | 0 |
| docket | 39 | 363 | 39 / 32 | 46 of 53 | 1 recovery |

Since the note, docket logged five try-it passes (review → try-it → publish), two design rounds and one
recovery event. Off-graph steps are still 0 of 687 rows. Gaps 1 to 3 still hold. Try-it (gap 4) has
now been taken five times, all in one repo, so the evidence for it is still thin.

What moves to the runner, from that evidence:

| Path | Evidence | Phase 2 |
| --- | --- | --- |
| start → select → prepare → build | every build, 0 off-graph | runner (writing the brief: agent) |
| build → review, correct → review | 67 + 20, 0 off-graph | runner moves; reviewer agent judges |
| review → correct / build / publish / try-it | 20 / 0 / 66 / 5 | runner moves on the verdict |
| try-it → publish / build | 5 / 0 | runner moves; presenter agent does the work |
| prepare → design → build | 2 | runner moves; builder, reviewer, presenter and writer agents work |
| publish → merge-approval → integrate → close-out → end | about 65 each | runner |
| merge-approval → review, integrate → review | 3, 1 | runner |
| recovery, fallback, hold, needs-coordinator | 1 event in 687 rows | agents (hold plus a recovery agent; question agent) until logged |

## Non-goals

- Porting the dispatch scripts to Elixir. The scripts stay the one implementation of each step (Q4).
- Any change to the docket window or the ticket format, or to Herdr (Q8, Q10 #9).
- A database, a web page or a service without a terminal (Q8, Q10 #4).
- A standing agent of any kind: no per-repo coordinator on call, no long session (Q2).
- Scheduled orient or lesson filing by the runner. Work started by the owner talking stays in owner-chat
  (Q3).
- Retiring `coordinator-start` or the dispatch skill. They stay the by-hand fallback until all four
  repos have moved. Retiring them is a later owner decision (Q10 #8).
- Reusing legacy foreman code beyond `Foreman.Fsm` and small helpers (sk-q-6ecfcbdaf8207800).
- Learned model routers, batch APIs, best-of-N builds, prompt compression, multi-agent fan-out, plan
  caching, GitHub merge queue, and calls to Jev from the runner (efficiency note: skip).
- A notice to the owner when a PR is ready. The efficiency note rates it the largest wall-time lever
  left (owner approval is 16.5% of wall time), but it is docket or Herdr work and needs its own ticket.
- Anti-goal: a runner that takes a step the factory graph does not have, or acts on anything it has no
  row for. That is a failure even if the build ends well.
- Anti-goal: a runner that merges anything the house merge guard would refuse a coordinator.

## Decisions

### What the runner owns

1. **(owner, sk-q-1011c4bf1c7618f3, Q1: A)** The runner owns the whole stage machine and takes the
   mechanical steps only: select, prepare, launch, publish, the wait for Approve, integrate and
   close-out. It calls a builder agent for design, build and correct, and a reviewer agent for review.
   Recovery, fallback and holds stay with an agent until their events are logged.
2. **(owner, sk-q-bbe08f5f873470ae, Q2: A)** No standing coordinator. The runner starts a fresh reviewer
   agent for each judgment call and takes back a fixed-shape verdict: pass, findings or sent back
   (decision 21). For anything it has no rule for, it stops that build, records a hold (decision 22) and
   starts a recovery agent with the build's record.
3. **(owner, sk-q-d8edc104eaf1b61a, Q3: A)** Coordinator work outside builds splits by what starts it.
   A build record can start work: new-work tickets named in a report, or the README when an epic closes.
   That work goes to an agent the runner starts at close-out (the `follow-up` worker, decision 17). Work
   started by the owner talking (orient, lessons, small changes) stays in owner-chat.
4. **(owner, sk-q-76e3201836b4008a, Q9: A)** A question from a build goes to a fresh `answerer` agent
   with the question, the brief and the ticket. It answers the build only when the brief, the spec or
   the records already settle it, and cites which. Otherwise it files a docket question for the owner on
   the ticket. The runner relays the owner's answer to the build.
5. **(owner, sk-q-64efa2104e0b3e09, Q10 #1 to #3)** Three writing jobs have no script today: the brief
   fills, the pull request title and body, and the close-out evidence text. Each is done by an agent the
   runner starts. Two by-hand steps become runner steps: confirming a build started within 60 seconds,
   and running the merge line that `closeout.py approved` prints. Merging still needs the owner's Approve
   on the current head, and that check does not change. Small merge conflicts, the try-it preview and
   recording, and design-round images stay agent work.
6. **(owner, sk-q-64efa2104e0b3e09, Q10 #6)** The runner can only take a step the factory graph has.
   Anything else is a hold and a recovery agent. This is the runtime refusal phase 1 left out. An
   observed fact is never refused: it is recorded, and a fact with no row holds the build (decision
   20).

### How the runner runs the steps

7. **(owner, sk-q-e55b6ddc56b7aebf, Q4: A)** The runner owns stage, timing and supervision. It runs the
   existing dispatch commands as its effects (`launch.py` prepare, fill, start, round, fallback;
   `closeout.py` publish, approved, regate, install, retire, records; `sync-main.py`; `loop_record.py`)
   and reads their exit codes and JSON. No port is committed to.
   (agent call) A step the runner needs that no script has is added to the scripts, not written in
   Elixir. Five are known:
   - `launch.py worker <worker> <ticket>` starts any factory worker with its harness, model, guard and
     labels from its worker file. Today only builders launch through the launcher.
   - `loop_record.py runner` appends a runner line (decision 23).
   - `loop_record.py event` takes the hold and recovery fields (decision 22).
   - Review entry is logged when review starts, not at the next procedure (phase-1 gap 2).
   - A sent-back round logs review → build. Today `launch.py round` from review always logs correct,
     so no procedure can log review → build today (the stage logs have none).

   Why: one implementation of each step serves both the runner and the by-hand coordinators.
   The runner runs the scripts from the skills main checkout (`~/dev/utils/skills`), in each repo's main
   checkout, with its own terminal's `HC_TERMINAL_ID`. So every stage-log `foreman` field names the
   runner. The tracked repos are the ones docket's registry lists (`ready-repos.py`); the runner keeps
   no list of its own.
8. **(owner, sk-q-64efa2104e0b3e09, Q10 #4; also the default played back with Q7,
   sk-q-1c2e20a9e9e018e6)** The runner keeps no database. On start it rebuilds each
   build from the records: the stage log and runner lines in `loop.md`, the report and review
   documents, docket's tickets, holds, questions and pull request approvals, and Herdr's terminals and
   labels. (agent call) If the records disagree in a way it has no row for (for example a live reviewer
   and a verdict already written for the same head), it holds that build with cause `rebuild`. It never
   guesses.
9. **(agent call) Notices wake the runner; records decide.** The runner learns of docket and build
   events in two ways:
   - **Messages.** Docket notices and build messages (`[<ticket> report] <path>`,
     `[<ticket> question] …`) arrive as lines on the runner terminal's input, the same way they reach a
     coordinator today.
   - **Polling.** It reads each repo's records on a fixed interval, 60 seconds by default, and on every
     wake: `go-state.py`, `docket ready --go --json`, `docket coordinator --json`, the open builds'
     `loop.md`, and `docket pull show` for each build at merge-approval.

   Herdr changes reach it through `hc events` filtered to its own children and `ticket=` labels. A
   message only triggers a read; the read decides. Why: docket says its notices can fail and are not
   sent while the window is closed, so polling is required anyway. Messages keep latency low.
   Screen text is never read to decide state (decision 32).
10. **(agent call)** Every agent the runner starts is a Herdr child of the runner terminal, labelled
    `ticket=<id>`, `runner.worker=<name>` and `runner.round=<n>`. Builders keep today's launch: their
    own space, and they outlive the parent. Each agent gets a fixed-shape packet as its first message,
    after its worker prompt (decision 18). It writes one result file at a path in the packet. The
    runner reads the file when Herdr reports the agent's turn ended. An agent that ends without a valid
    result file holds the build with cause `agent-failed`.

    **Answerer result (rows 14–16):** The result file contains one JSON object with exactly the keys
    for its outcome:
    - `{"outcome":"answered","answer":"<answer>","citation":"<approved path or ticket reference>"}`
      uses nonblank strings and cites the relevant section when available.
    - `{"outcome":"owner","question_id":"<filed Docket question ID>"}` names the `text` question filed
      on the build's ticket. The runner checks the question belongs to that ticket and relays
      `answer.write` only when the question is answered.

    `validate_result.py answerer <file>` checks the shape only and prints the validated object as JSON.

### Where it lives and how it is checked

11. **(owner, sk-q-6ecfcbdaf8207800, superseding Q7 sk-q-1c2e20a9e9e018e6)** The runner lives in the
    `rpmessner/foreman` GitHub repo, in a fresh checkout at `~/dev/utils/foreman`. It is written from
    scratch. Only `Foreman.Fsm` and small helpers may be ported, without a long read of the old code.
    The old checkout is `~/dev/utils/foreman.old`. Retiring old foreman (sk-k6c) blocks the first runner
    build ticket, not this spec (owner, sk-q-9c758ac40537f025).
    (agent call) The Mix project is the repo root: OTP application `:foreman`, release `foreman`. Why:
    the repo exists for the runner, a subfolder would add a path to every command, and the name matches
    the factory's `foreman` role. The runner reads and writes nothing under `~/.config/foreman`. Docket
    still keeps its registry there until the survey's docket item 1 lands
    (sk-q-7e3bedf127a31a55, pick 1).
12. **(owner, sk-q-7e3bedf127a31a55, picks 3 and 4; sk-q-64efa2104e0b3e09, Q10 #11)** The machines
    are tables with a pure `step`, built on a port of `Foreman.Fsm`: compile-time checks, claimed and
    observed events, effects as data, and generated Mermaid with a golden matrix. The blueprint is the authority. The runner's
    machines are generated from it and carry its digest.
    (agent call) Rows live under an `x-runner` key in `factory/factory.yaml`, so skills keeps one
    declared flow for runner and coordinators:
    - each blueprint stage lists the runner states it holds;
    - the blueprint scope lists the rows (from, event, guard, to, effects), naming guards and effects
      only.

    Their code lives in the runner. A mix task generates the Elixir table, and the check regenerates it
    and fails on any difference (the fork's decision 11, from `docs/specs/foreman-fork/`).
13. **(agent call) House rules the factory check adds** (adapted from the fork's decision 14, picks 4
    and 5):
    - every runner state is held by exactly one stage, or is an end state;
    - a hold or an open build question is an event inside the stage it interrupts, not a state of its
      own stage;
    - every row that crosses stages, claimed or observed, is on a blueprint edge. The one exception is
      the abandon row to `end`, from `x-house.abandon`;
    - every blueprint edge has at least one row;
    - every gate maps to exactly one docket approval kind (Go, design question, Approve), and each kind
      to one gate.
14. **(agent call) How the runner's gate and the skills gate meet.** The skills gate does not run the
    runner's tests. They meet at the blueprint:
    - The runner repo pins a skills commit and its blueprint digest.
    - The runner's gate (`mix precommit`) checks format, compiles with warnings as errors, and runs the
      tests.
    - It runs skills' own factory check (`scripts/check_factory.py`) on the pinned factory, so both
      agree on what is valid.
    - It regenerates the machine and compares it.
    - It runs the model check of the generated table (decision 15).
    - At runtime, the runner compares the digest of the skills main checkout's live `factory.yaml` with
      its compiled digest. What it does on a difference is decision 34.

    A skills pull request that changes the blueprint is followed by a runner pull request that bumps
    the pin.
15. **(owner, sk-q-64efa2104e0b3e09, Q10 #11)** The generated table is model-checked against
    `factory.yaml` with the same kind of check as sk-xr6.6 (the repo-local `verify-factory-stage-log`
    skill). The merge-approval check is rerun for the runner. The pack's State section has the first run: six rules, all hold, each caught
    by a mutant.
16. **(owner, sk-q-f4d219a1113ec930, Q8: A)** The runner runs in one visible Herdr terminal. It prints a
    line for each stage change, hold and agent it starts. `docket park`, build limits and holds stop it
    as they stop coordinators today. Closing the terminal stops it, and restarting resumes from the
    records. No change to the docket window. (agent call) Line shape:
    `HH:MM:SS <repo> <ticket> <from> → <to> (<reason>)`, `… HOLD <cause>: <reason>`,
    `… AGENT <worker> <address>`. Closing the terminal also ends the agents it started, which are its
    children. Builds outlive it, as they outlive a coordinator.

### Workers and records

17. **(owner, sk-q-64efa2104e0b3e09, Q10 #7; agent call for the set and names)** Every agent the
    runner starts is a factory worker with a worker file (`factory/workers/<name>/worker.md`). The
    file sets its harness, model and reasoning level (`harness.reasoningLevel`), so a model change is a one-line edit. New workers:

    | Worker | Role | Started at | Writes | Tier | Why separate |
    | --- | --- | --- | --- | --- | --- |
    | `reviewer` | review | review, design mockup check | review document with the verdict (decision 21) | strong: pi at high reasoning (decision 37) | judgment; read-only, so it never writes to the branch |
    | `briefer` | spec | prepare; design → build | fills file for `launch.py fill` | strong | the brief decides what gets built |
    | `writer` | custom | publish (PR title and body, `pr` skill); design (pictured question); close-out (evidence text) | one text file per job | cheap | short, shaped text from records; a cheap tier saves money (efficiency option 3) |
    | `answerer` | triage | a build question | answer with a citation, or a filed docket question | strong | must not answer what the records do not settle |
    | `recovery` | custom | every hold but an owner hold | recovery record (decision 22) | strong | the case with no rule |
    | `follow-up` | custom | close-out | new-work tickets from the report; README at epic close | strong | Q3: work the build record starts |
    | `presenter` | verify | try-it; design images | preview, seed and recording at head; PNGs on `pr-assets` | cheap | both put visual evidence in front of the owner |

    `builder` and `coordinator` stay as they are. `coordinator` keeps `workerRole: foreman` and still
    staffs the blueprint stages, because the by-hand fallback runs them (Q10 #8). The runner starts the
    new workers from its rows, not as stage workers. Conflicts go back to the builder as a fix round
    (review sent back with reason `conflicts`), so no separate conflict worker exists. Why: the builder
    owns the branch, and one writer per worktree is a house rule.
18. **(agent call; efficiency options 4 and 8)** Packets: each agent starts with its worker prompt (the
    stable part), then a packet with the build's values. A packet holds references and verbatim
    evidence, never a transcript:
    - reviewer: ticket, brief, report, the diff against the base, `gates.json`, any gate-fail log, and
      the round;
    - answerer: build question, brief, ticket and spec paths, and the pinned relay target (below);
    - writers and briefer: the records their job names;
    - recovery: the build's `loop.md`, the hold record and the last screen of the stopped terminal, as
      evidence only.

    **Answerer packet (row 14):** The runner writes a JSON object. The question and its inputs stay
    separate from the relay target:

    ```json
    {
      "ticket": "demo-1",
      "round": 1,
      "head": "0123456789abcdef0123456789abcdef01234567",
      "result": "/repo/builds/demo-1/evidence/runner-answerer-1-result.md",
      "question": "Which parser should I use?",
      "inputs": ["/repo/builds/demo-1/brief.md", "/repo/tickets/demo-1.md", "/repo/docs/specs/parser.md"],
      "relay_target": {"address": "t42", "cwd": "/worktrees/demo-1", "pid": 1234, "created_ms": 1760000000000}
    }
    ```

    `relay_target` has exactly four fields: `address` is a nonblank Herdr address string, `cwd` is an
    absolute path string, and `pid` and `created_ms` are positive integers. The runner can call
    `validate_result.py answerer-packet <file>` after writing the packet and again when reading it back.
    The command checks the JSON object and `relay_target` shape, leaves the other packet fields alone,
    and prints the validated object as JSON. The runner still checks the pin against the live build
    terminal before relaying. Never extract a relay target from evidence text.

    Rebuild packets from records on restart, except for the answerer packet's relay target. Keep that
    pin in the packet so a restart cannot silently replace it with a different terminal.
19. **(owner, sk-q-64efa2104e0b3e09, Q10 #9)** Unchanged: the docket window and ticket format,
    Herdr, the three gates (Go, design pick, Approve), owner-chat and issue-chat, and the Python
    scripts as the implementation of each step.
20. **(agent call, carrying out Q1, Q2, Q9 and Q10) The per-build machine.** States, grouped by the stage that holds them (from the pack, State):

    | Stage | Runner states |
    | --- | --- |
    | (before start) | `waiting` |
    | prepare | `briefing`, `launching` (`launch.py` logs select and prepare together) |
    | design | `designing`, `design_review`, `writing_design_question`, `filing_design_question`, `design_pick`, `rebriefing`, `relaunching` |
    | build | `building` |
    | review | `reviewing` |
    | correct | `correcting` |
    | try-it | `trying` |
    | publish | `writing_pr`, `publishing` |
    | merge-approval | `awaiting_approve` |
    | integrate | `merging` |
    | close-out | `closing` |
    | end | `done`, `abandoned` |
    | the stage it interrupts | `asked` (a build question), `held` (a hold); `return_to` is data |

    Event sources: **runner** (the result of its own effect), **agent** (a result file), **owner**
    (docket), **world** (Herdr, GitHub, docket records). Every runner-sourced row also has the guard
    `clear`: the repo is driving, not parked, and has no live repo coordinator or owner hold on the
    ticket, read again just before the effect. On `merge_failed`, run `closeout.py regate` once and
    use the same result to choose between rows 29 and 30.

    | # | From | Event (source) | Guard | To | Effects |
    | --- | --- | --- | --- | --- | --- |
    | 1 | waiting | go_ready (world) | Go on the ticket or its epic, unclaimed, slot free, live blueprint digest equals the compiled one (decision 34) | briefing | `launch.py prepare`; start briefer |
    | 2 | briefing | brief_written (agent) | | launching | `launch.py fill`, `launch.py start` |
    | 3 | launching | started (runner) | no visible change, or one already picked or specified | building | |
    | 4 | launching | started (runner) | visible and not yet picked | designing | |
    | 5 | designing | images (world: build message) | | designing | start presenter: copy reviewed PNGs to `pr-assets`, send the SHA to the build |
    | 6 | designing | reported (world) | | design_review | start reviewer on the mockups |
    | 7 | design_review | verdict pass (agent) | | writing_design_question | start writer for the pictured design question |
    | 7a | writing_design_question | design_question_written (agent) | | filing_design_question | `file_design_question` |
    | 7b | filing_design_question | design_question_open (runner) | clear | design_pick | `closeout.py retire --design-round` |
    | 8 | design_review | verdict findings (agent) | | designing | `launch.py round` |
    | 9 | design_pick | picked (owner) | | rebriefing | start briefer for the real build |
    | 10 | design_pick | revise (owner) | | designing | design round through `launch.py` |
    | 11 | rebriefing | brief_written (agent) | | relaunching | `launch.py prepare`, `fill`, `start` |
    | 12 | relaunching | started (runner) | | building | |
    | 13 | building | reported (world: message and report file) | review required, routing unknown, or not explicitly non-visible | reviewing | log review; start reviewer |
    | 13a | building | reported (world: message and report file) | routing explicitly waives review and build is non-visible | writing_pr | start writer; publish logs `build → publish` only after gates pass |
    | 14 | designing, building, correcting | question (world: build message) | | asked | start answerer; `return_to` = from |
    | 15 | asked | answered (agent, with a citation) | | return_to | relay the answer to the build using decision 23 |
    | 16 | asked | owner_answered (owner) | | return_to | relay the answer to the build using decision 23 |
    | 17 | reviewing | verdict pass (agent) | visible | trying | log try-it; start presenter |
    | 18 | reviewing | verdict pass (agent) | not visible | writing_pr | log publish; start writer |
    | 19 | reviewing | verdict findings (agent) | | correcting | `launch.py round`; after 3 fix rounds, the `stuckReview` model |
    | 20 | reviewing | verdict sent back (agent) | | building | `launch.py round`, sent-back form (decision 7) |
    | 21 | correcting | reported (world) | | reviewing | log review; start reviewer |
    | 22 | trying | presented (agent) | | writing_pr | log publish; start writer |
    | 23 | trying | try_failed (agent) | | building | `launch.py round` |
    | 24 | writing_pr | pr_written (agent) | | publishing | `closeout.py publish` with the brief's gates |
    | 24a | writing_pr | routing_requires_review (runner) | clear | reviewing | log review; start reviewer |
    | 25 | publishing | published (runner: exit 0, PR at head) | | awaiting_approve | print the PR line |
    | 26 | publishing | gate_failed or conflict (runner) | | reviewing | log review; start reviewer with the log |
    | 27 | awaiting_approve | approved (owner: Approve on this head) | Approve names the current head | merging | `closeout.py approved`; hold on an interrupted attempt, otherwise run the printed merge through the guard (decision 31) |
    | 28 | awaiting_approve | head_changed or sent_back (world) | | reviewing | log review; start reviewer |
    | 29 | merging | merge_failed (runner) | `closeout.py regate` result: pass | merging | `closeout.py approved` again; hold on an interrupted attempt |
    | 30 | merging | merge_failed (runner) | `closeout.py regate` result: fail | reviewing | log review; start reviewer |
    | 31 | merging | merge_verified (runner) | | closing | `sync-main.py`; `closeout.py install` (the runner starts the close-out evidence writer on success) |
    | 32 | closing | evidence_written (agent) | | closing | `closeout.py retire --close`; start follow-up; records PR (decision 24) |
    | 33 | closing | retired (runner) | | done | |
    | 34 | any but waiting and the end states | abandoned (owner: typed Docket instruction) | `pending_abandon_for_current_build` | abandoned | log `end`; `closeout.py retire T --keep REASON --abandon` with the owner's reason; verify retirement and record the typed outcome. Create no ask or hold. |
    | 35 | any but waiting and the end states | no row; timeout; result unknown; agent-failed; launch-failed; install-failed; usage limit | | held | log hold; `docket hold`; start recovery |
    | 36 | any but waiting and the end states | owner hold (owner) | | held | log hold; for a stop instruction, `instruct.py stop` |
    | 37 | held | recovery resume (agent) | `resume_at` matches `return_to` | `return_to` | `docket release`; log recovery |
    | 38 | held | recovery owner (agent: validated result names the Docket question or step on this ticket in `waits_on`) | | held | wait on that ID |
    | 39 | held | owner released or answered (owner) | No active Docket hold remains. For an answer, the exact `waits_on` question is answered or step is done; use the recovery result's `waits_on`, or the hold's linked ask if there is no recovery owner result. | return_to | log recovery |
    | 40 | held | owner resume (owner: pending `resume` instruction) | `matching_owner_stop` | return_to | record resume with `instruct.py outcome` and verify the stop hold cleared; log recovery |

    A writer started via row 13a returns via row 24a if the review waiver is no longer available,
    including an unknown routing read. This also applies if `closeout.py publish` detects the change
    after the runner's recheck and exits 1 at `gates` with `no review recorded for this head; run review before publishing`.
    Treat that result as `routing_requires_review` while still in `writing_pr`, not as a failed gate in row 26.

    Row 34 reads `docket instruction list --json` separately from note-based instructions.
    `pending_abandon_for_current_build` requires `kind: abandon`, `state: pending` (not already handled),
    and the same ticket, numbered brief and effective terminal as the current build. A failed or unreadable
    list is unknown. An ordinary confirmation or free text isn't a typed instruction. Under the runner's
    retirement lock, re-read and match the ID, build and acceptance before acting; record the outcome only
    after verifying retirement. See [Go queue](../../skills/dispatch/go-queue.md#pending-abandonments).

    Row 36 starts no recovery agent. `instruct.py stop` owns the interrupt, instruction-linked
    Docket hold, and stop outcome. For row 40, `matching_owner_stop` requires a pending resume
    recorded after this build's completed stop, with the ticket still held on `instruction:<stop-id>`
    for that stop and no newer binding stop. Recheck before acting. Use `instruct.py outcome` for
    acknowledgement, attempt, completion and reconciliation; it releases the matching hold on
    completion. Confirm the hold cleared before logging recovery or advancing. Row 39 is for a
    release or linked answer already observed, not a request to release. While held, leave other
    pending instructions (including another stop) for the coordinator without emitting a hold or
    missing-rule fact. This is the held-state exception to decision 25.

    **Row 7 continuation.** Supply the writer a JSON result path per design ticket and the reviewed mockup
    report. Once the current round's drafts are present, run from the main checkout, for each ticket:
    `python3 "$D/file-design-question.py" TICKET --draft DRAFT.json --report REVIEWED-REPORT.md` (`D` is the
    dispatch scripts directory). For a revision add `--supersedes QUESTION` for the replaced proposal, per
    `to-tickets`. The script accepts only the ticket's reviewed `Image: URL` lines, in order. Exit 0
    prints `{"ticket": "TICKET", "id": "QUESTION", "status": "open"}` after reading the matching open
    question back from Docket. Emit `design_question_open` only after that confirmation for every
    ticket in the round. On refusal, follow the runner's hold path; do not retire. `retire --design-round`
    still checks the image proofs and accepts open or answered questions.

    For rows 27 and 29, `approved` on a recorded build writes `- Approval attempt: ` in
    `loop.md` before checking approval. The JSON names `pull`, `head` and `status` (`started`).
    On restart, a later `cleared` line for that pin or a later allowed `merge-approval → integrate`
    row with evidence `<pull> at <head>` resolves it. An older integrate row, even at the same
    head, is not a receipt for a retry. An unresolved attempt goes to row 35 (`result unknown`):
    report its pull and head and do not run the approval or merge again until inspected.

    Rules, in the owner's words, checked by TLC on the pack's model:
    1. No build leaves waiting without Go.
    2. Every step follows a blueprint edge; a hold or a question stays in its stage.
    3. Nothing merges unless the owner's Approve names the current head.
    4. Nothing is published unless the reviewer passed the current head or routing explicitly waives review for a non-visible build.
    5. A visible change is picked in design before build.
    6. A visible change is tried at the current head before publish.

    Checked by unit tests, not the model: a held build takes no step but recovery, owner release or
    abandon; one writer per worktree (no reviewer, presenter or
    merge while the builder's turn is live). The per-repo model (decision 26) checks that a paused or
    watching repo takes no claimed step.
21. **(agent call) Verdict record.** The reviewer writes the build's review document
    (`docket doc path review <ticket> --next`), with front matter the runner reads:
    `verdict` (pass, findings or sent-back), `ticket`, `round`, `head` and `base` (full SHAs),
    `reasons` (sent-back only: `checks-failed`, `conflicts`), `findings` (each: `severity` critical,
    important or minor; `axis` standards, spec, risk or ux; `where`; `what`; `fix`), and `reviewer`
    (worker, harness, model, terminal). Prose follows.
    - `findings` needs at least one critical or important finding.
    - `pass` may carry minor findings, which the writer lists in the PR body.
    - A verdict whose `head` is not the branch head is stale: the runner starts one fresh reviewer, and
      holds the build if the second verdict is also stale.
    - A malformed verdict holds the build with cause `agent-failed`.

    Why the review document: docket already has the kind, with rounds, so docket needs no change.
22. **(agent call) Hold and recovery records.** A hold is a stage-log `hold` event with these fields
    added:
    - `cause`: `missing-rule`, `timeout`, `result-unknown`, `agent-failed` (an agent or the build ended
      without its result file or report), `launch-failed`, `install-failed`, `usage-limit`, `rebuild`,
      or `owner`;
    - `state`: the runner state;
    - `fact`: the event and its source;
    - `recovery`: the recovery agent's address.

    The runner also runs `docket hold <ticket> --reason "<cause>: <reason>"`, so the docket window shows
    it. The recovery agent writes a result with:
    - `outcome`: `resume` (with `resume_at` equal to `return_to`), `owner` (it filed a question or step
      on the ticket), or `abandon` (only with the owner's answer);
    - `reason` and `evidence`.

    (owner, fm-q-b0f991ac71a0aa4f, replacing fm-q-cc56e9defa91ec90) Recovery resumes only at the
    interrupted state (`return_to`). The normal rows move the build on from the records at the next
    read. On resume, the runner logs a `recovery` event with those fields and releases the docket hold.
    A usage limit is a hold. The recovery agent may run `launch.py fallback`. Why: Q1 keeps fallback
    with an agent until it is logged, and phase 1 logged none.
23. **(agent call) Runner lines.** Facts only the runner has go into the same `loop.md`, under the loop
    lock, as `- Runner: {json}` lines written by `loop_record.py runner`. Kinds:
    - `watch`: `entry_at`, `from`, `coordinator_to`, `runner_to` (null when no row matches), `agree`
      (boolean), `facts`, `runner_version`, `factory_digest`;
    - `watch_skipped`: `stage_index` (zero-based index among stage moves in this ticket's log),
      `table_digest` (the watcher's pinned factory digest), `live_digest` (the live `factory/factory.yaml`
      digest), and `reason` (a short, nonblank single line). Both digests must be 64 lowercase hex
      characters and must differ. Do not send `agree`;
    - `agent`: `worker`, `harness`, `model`, `terminal`, `round`, `head`, `inputs`;
    - `result`: `worker`, `path`, `outcome` (a plain outcome word, such as `answered` or `owner`);
      optionally `digest` (64 lowercase hex characters, SHA-256 of the result file's bytes) and
      `question_id` (a Docket question ID string, `<prefix>-q-<16 hex digits>`, for an owner answer).
      Do not pack the digest or question ID into `outcome`. Old receipts without either field still validate;
    - `relay_attempt`: `relay_id`, `terminal`;
    - `relay_delivered`: `relay_id`, `terminal`.

    For rows 15 and 16, use one stable `relay_id` for the build's question, regardless of who
    answers it. Recover the same ID from the question's durable handoff on restart. Do not change
    it when the worker or the target build terminal changes. Use a different ID for a different
    question. `terminal` is the exact `hc` address targeted by the send. Both fields are nonblank,
    single-line strings without surrounding whitespace. The command adds `at` and `kind`.
    Do not record the answer text.

    Replay the active build's relay receipts in file order, keyed by `relay_id`:

    | State | Next receipt | New state |
    |---|---|---|
    | `unsent` (no receipt) | `relay_attempt` | `ambiguous` |
    | `ambiguous` | `relay_delivered` for the same terminal | `delivered` |

    No other transition is valid. The command checks this under the loop lock and syncs each
    receipt to disk before reporting success. Only a successful attempt append authorizes a new
    `hc send`. Append delivery only after a positive send reply. On restart, `delivered` lets the
    build return to `return_to` without another send. An unpaired attempt holds with `result-unknown`,
    even if the runner might have stopped before the send. A lost reply, a failed receipt command,
    or invalid history does not authorize another send.

    Why `loop.md`: it is already the one per-build record. It never rides the build's pull request, and
    it rides the records pull request (factory decision 3), so watch evidence is public and needs no
    new file kind.
24. **(agent call)** Records pull requests follow publish, approve and merge in a small per-repo job,
    with the same rules as a build (`closeout.py records`, `approved --pull`). docket's `records_only`
    rule merges them without Approve where the repo allows it. When: at epic close (`finished_epic` from
    retire, `finished_epics` from `go-state.py`), as coordinators do today. That keeps the owner's
    Approve clicks for records to one per epic.
25. **(agent call) Owner instructions.** `go-state.py` lists `pending_instructions`. A `stop` is
    mechanical: the runner holds the ticket's build with cause `owner` and records the outcome with
    `instruct.py`. Any other instruction is free text from the owner, so it has no rule. The runner holds
    the build and starts a recovery agent with the instruction, and that agent records `seen`,
    `acting` and `done` with `instruct.py`. Why: Q2 sends anything without a rule to an agent, and an
    instruction is the owner talking (Q3).
26. **(agent call) The per-repo machine.** States: `watching` (records only), `driving` and `paused`
    (docket park). The repo drives only when its mode is drive, it is not parked and no repo coordinator
    is live. The runner checks this again before every claimed step. A coordinator started by hand
    moves the repo back to watching: that is the fallback, and it needs no handover. Model-checked in
    the pack; without the fresh read, a mode change between read and step breaks the rule. The mode
    is set as decision 35 says.
27. **(owner, sk-q-64efa2104e0b3e09, Q10 #5; the default played back with Q8,
    sk-q-f4d219a1113ec930)** One runner per machine covers every tracked repo: a supervisor
    per repo and a state machine per build. It replaces the global coordinator. (agent call) The
    replacement happens when skills starts driving (phase S): the runner takes the `global-coordinator`
    role and follows `global.md` for repos it does not drive:
    - it forwards notices to a live repo coordinator;
    - it handles records-only merges with `closeout.py approved --pull`;
    - it reports a covered repo as decision 38 says.

    Before phase S, the runner has no role label and only polls.
28. **(agent call) Repo differences.** A repo's `.factory/imports/house.yaml` notes are prose tied to a
    stage. The runner puts each note into the packet of the agent working that stage. A note on a stage
    no agent works (select, publish, merge-approval, integrate, close-out) is a missing rule:
    - the repo does not move to driving until each such note is either a declared rule (gate commands in
      the brief's Done when, or an install in `.agents/closeout.toml`) or handed to an agent stage;
    - the runner holds at that stage if a new one appears.

### Takeover

29. **(owner, sk-q-51b74b26feda4dd8, Q5: A; sk-q-4895ab736a4a6bf1, Q6: all four)** Watch first, then
    skills, then the rest.
    - **Phase W (watch skills).** Coordinators still run skills builds. The runner follows each one,
      replays the stage log and facts, and writes a `watch` line for each comparison. If the pinned
      factory digest differs from the live digest, the runner writes `watch_skipped` instead.
      `loop_record.py tally` counts those rows separately (`watch.not_comparable` in JSON when nonzero).
      A skip does not cover a stage move or extend or reset the agreement streak.
      Watching ends when the runner has followed 10 skills builds from select to end and agreed on
      every stage change in the last 5. A disagreement is filed
      as a ticket and resets the count of 5. (agent call) The runner files it with `docket new` from a
      fixed template in the skills main checkout (type bug, discovered from the build's ticket). The
      count is computed from `watch` lines, not from tickets.
    - **During W, coordinators also log** recovery, fallback and hold events, and stamp review apart
      from build. This closes phase-1 gaps 1 and 2 before the runner drives anything.
    - **Phase S (drive skills).** The runner runs skills builds itself. The other repos move after the
      runner has run 5 skills builds from select to end with no hold for a missing rule.
    - **Phase R (the rest).** docket and dotfiles move, and form-engine when it returns from parked
      (decision 36). They have no watch phase; their by-hand coordinators are the fallback.

    (owner, sk-q-a63ce45e1b0f6714; sk-q-9c758ac40537f025) Rollout order before phase W. Two things
    must both happen before the first runner build ticket starts, in either order:
    - the owner approves onboarding the foreman repo to docket, in that repo's main checkout
      (decision 39);
    - sk-k6c retires the old foreman and frees the repo.

    Each repo moves from watching to driving through decision 35's mode key, once its bar is met.

    (agent call) "Agree" is judged on what the table decides, not on what agents decide. The verdict
    a coordinator reached is an input, read from its next stage (correct means findings). The runner
    agrees when its row for that input and the guards it can read gives the same next stage. It
    disagrees when no row matches.
30. **(owner, sk-q-64efa2104e0b3e09, Q10 #8 and #10; narrowed by sk-q-8720a367463d706a)** Phase 2
    is done when each tracked repo that is not parked (skills, docket and dotfiles today) has had a
    build run from select to end by the runner, and the last 5 runner builds across them had no hold
    for a missing rule. form-engine is parked, so it is not part of the bar (decision 36).

### Non-negotiables (owner, sk-q-7e3bedf127a31a55, pick 9; lessons from old foreman's worst bugs)

31. **Every command the runner runs passes the house pre-command hooks** (`~/.claude/hooks/`, the
    scripts pi's house-guard runs) before it runs, and fails closed if a hook cannot run. (agent call)
    Why: the runner is not a harness, so no hook would otherwise see its `gh pr merge`. This is how
    Approve on the current head stays unchanged (Q10 #2).
32. Other rules:
    - Run from a release, never a live checkout. The terminal runs the built `foreman` release.
    - Every external command has a hard OS-level timeout that kills its process group.
    - A timeout or crash of a command that may have acted is `result unknown`, never "not saved". The
      build holds with cause `result-unknown`, the line says `result unknown: check <what>`, and the
      runner never repeats a non-idempotent step without a lookup.
    - A failed attempt never blocks a retry. Transient answers (GitHub `mergeable: UNKNOWN`) are retried,
      not recorded as failures.
    - The runner stops only what it started, by the address or PID it recorded. It never matches by
      pattern.
    - It reads Herdr events, not screens. `hc read` is evidence for a recovery agent only.
    - Claimed events name their actor, and a builder cannot fire a runner event.
    - Idle is not "needs the owner": only questions, holds and gates reach the owner.
    - A pull request belongs to a ticket by its branch, title or changed ticket files, never by a
      mention in its body (survey item 5, pick 2; docket fixes the same bug on its side).

### Efficiency options (from `notes/2026-12-19-research-orchestration-efficiency.md`)

33. **(agent call)**

    | # | Option | Verdict here |
    | --- | --- | --- |
    | 1 | Deterministic runner for mechanical stages, event-driven waits | Adopt: this spec |
    | 2 | Cut owner-approval latency | Adopt, outside the runner: a docket or Herdr ticket. The tally measures merge-approval → integrate before and after. |
    | 3 | Fixed model and effort per stage | Adopt: `model` and `reasoningLevel` in each worker file (decision 17) |
    | 4 | Structured handoff packets | Adopt: decision 18 |
    | 5 | Quota-aware account choice at launch | Adopt, inside `launch.py` and `model_fallback.py` (scripts own launching, Q4); not a phase-2 bar |
    | 6 | Template-first writing jobs | Trial: close-out evidence from a template beside the writer's for 5 builds, then the owner chooses |
    | 7 | Overlapping stages | Trial later, once the runner's stage log shows the waits |
    | 8 | Stable shared prompt prefix | Adopt as hygiene: worker prompt first, the packet after |
    | 9 | Resume the builder for a sent-back round | Skip in phase 2; `launch.py round` already reuses a live builder |
    | 10 to 17 | Jev, routers, batch, best-of-N, compression, fan-out, plan caching, merge queue | Skip |

### Owner answers to the draft's open decisions

34. **(owner, sk-q-c404f9d27eae12d2, D1: A) The factory changes under a running runner.** The live
    blueprint digest can differ from the compiled one. When it does, the runner finishes in-flight
    builds on the compiled machine and starts no new ones. It prints one line and selects nothing until
    a runner with the new pin runs. Why: in-flight builds keep the graph they started on, and nothing
    new runs on a graph people no longer see.
35. **(owner, sk-q-46302318f74f1c8b, D2: A) How a repo changes mode.** The mode is the
    `x-house.runner: watch | drive` key in the repo's `.factory/imports/house.yaml`. It changes by a
    pull request that the owner Approves, and the runner rereads it on every poll. A missing key means
    `watch`. The owner's Approve is the gate, the change is in git, and coordinators see the mode in the
    same file as the repo's differences.
36. **(owner, sk-q-8720a367463d706a, D3: B) form-engine is parked.** Phase 2 is done over the repos
    that are not parked (decision 30). form-engine's first runner build is its own ticket, for when it
    returns.
37. **(owner, sk-q-b2c2b95c77fbcfac, D4: A) The reviewer's model.** The `reviewer` worker starts on pi
    with a strong model at high reasoning, on the metered API. Its cost is unknown (efficiency note,
    unknown 2). Tokens per review are measured from the `agent` lines before this is revisited. A change
    stays a one-line edit (decision 17).
38. **(owner, sk-q-849f577131bcf441, D5: A) Covered-repo notices.** Once the runner replaces the
    global coordinator (decision 27), the runner sends what the global coordinator told the owner in
    chat in two places: a docket Inbox message (`docket message`) and a line in the runner terminal.
39. **(owner, sk-q-a63ce45e1b0f6714, D6: A) Where runner build tickets live.** The foreman repo is
    onboarded to docket, with its own prefix and coordinator. Its epic is linked from sk-xr6. Runner
    code, its gate and its pull requests live there. Onboarding needs the owner's approval in that
    repo's main checkout. It comes before the first runner build ticket, which sk-k6c also blocks
    (decision 29's rollout order).

## Acceptance checks

General (before phase W):

1. `mix precommit` passes in the runner repo. The generated table's digest equals the blueprint digest
   of the pinned skills commit. In a copy of `factory.yaml`, removing an edge, adding a row across
   stages with no edge, or leaving a state with no stage each fails the check with a message that names
   it.
2. The golden matrix and Mermaid of the runner machine are committed, and regenerating changes nothing.
   Removing one row fails compilation with the `Foreman.Fsm` coverage check.
3. TLC on the generated table holds rules 1 to 6. A mutant for each rule is caught, as in the pack: no
   Approve guard, visible skipping design, visible skipping try-it, head change kept, report straight to
   publish, select without Go. The merge-approval verify skill, rerun against the runner, passes.
4. In a scratch repo and docket project, a merge with no Approve on the current head is refused by the
   hook. The build holds, and no `gh pr merge` runs. Compare: the same refusal a coordinator gets today.
5. Restart: kill the runner terminal with a build at review and another at merge-approval, then start
   it again. Both resume at the same stage. No duplicate agent is started and no stage-log line is
   repeated (diff `loop.md` before and after).
6. A stub command that hangs is killed at its timeout. Its build holds with cause `timeout`, and a
   second build in the same repo keeps moving.
7. A publish stub that pushes and then times out gives `result unknown: check <PR>`. There is no second
   push.
8. `docket park --owner` stops every claimed step in that repo within one poll interval, and
   `docket unpark --owner` resumes them. In-flight builds in other repos are unaffected.
9. Decision 34 (factory changed) is tested in a scratch repo with two builds, one in flight and one
   ready with Go. Editing an edge in the live `factory.yaml` while the runner runs prints one line.
   The in-flight build still reaches `end` on the compiled machine, and the ready build is not
   selected. Restarting with a runner pinned to the new digest selects it.
10. Decision 35 (mode key) is tested in a scratch repo. With no `x-house.runner` key, or with `watch`,
    the repo only gets `watch` lines. Merging a change to `drive` makes the runner drive it by the next
    poll. Merging `watch` back stops claimed steps by the next poll.

Phase W (watch skills):

`loop_record.py tally` is the source for the measures in acceptance items 12–14. It reads the
Runner and stage log lines in `loop.md` and reports the measures as text or with `--json`.

11. Every coordinator stage change in a followed skills build has a `watch` line in its `loop.md`.
12. `foreman tally` reports 10 followed skills builds from select to end, with every stage change in the
    last 5 agreed.
13. A seeded disagreement in the scratch repo (a step the table has no row for) writes `agree: false`,
    files a docket ticket and resets the count.
14. In the last 5 watched builds, each review has its own entry time, and no review exit shares a second
    with review entry. Today that happens in 33 of 38 skills review exits. Each recovery, fallback or
    hold that happens is logged.

Phase S (drive skills):

15. A skills build runs from select to end with no coordinator. The owner acts only at Go, the design
    pick (if visible), Approve and any question. Every stage-log line names the runner's address. Every
    `agent` line's harness and model match its worker file. The reviewer's lines show pi and the
    strong model at high reasoning (decision 37), with tokens per review recorded.
16. Changing the reviewer's model in its worker file changes the next reviewer's argv in `hc get`, with
    no other edit.
17. A build question that the brief settles gets an answer citing the brief. One it does not settle
    becomes a docket question, and the owner's answer reaches the build (`hc read` on the build).
18. A fact with no row (for example a pull request closed without merge) holds the build with cause
    `missing-rule`. Docket shows the hold, and a recovery agent starts with the build's record. Recovery
    resumes at the interrupted state; the normal rows move the build on at the next read.
19. `coordinator-start` in skills while the runner drives moves skills to watching within one poll
    interval, with no step taken twice.
20. `foreman tally` reports 5 runner skills builds from select to end with no `missing-rule` hold.

Phase R (other repos):

21. `docket coordinator --json` names the runner as the global coordinator. A notice for a covered
    repo reaches it. The owner gets it both as a docket Inbox message and as a runner terminal line
    (decision 38).
22. docket and dotfiles each have a runner build from select to end. Each repo's differences are
    honoured: docket's Mac check runs at the exact head on work_mac. form-engine is parked and not
    required; its first runner build is its own ticket (decision 36).
23. The last 5 runner builds across the repos that are not parked have no `missing-rule` hold. Done
    (decision 30).

## Verification plan

- Seams, highest first:
  - the runner against stub scripts: a fake dispatch folder whose commands return recorded exit codes
    and JSON, in a scratch repo with a scratch docket project and scratch Herdr terminals. This covers
    checks 4 to 10, 13 and 18;
  - the pure `step` (ExUnit, plus property tests over random event sequences);
  - the generator (golden files);
  - the TLC model of the generated table.
- Real dispatch scripts run only in the scratch repo until phase W, where the runner only reads.
- Phase W runs on live skills builds with no runner effects except `watch` lines and disagreement
  tickets.
- First runner build ticket: probe that `hc send` to a plain program delivers one line per message, and
  `hc events` filtering. Neither has been checked yet (house rule 9: probe, don't guess). Without a
  clean line, the runner relies on polling alone.
- Skills gate (`scripts/check.py`, dispatch suite) stays green for the script changes in decision 7.

## Ask-first boundaries

- Driving any repo before its bar (decision 29) is met and its mode is set to `drive` (decision 35).
- Any docket code change, or a change to how a dispatch script behaves for coordinators beyond decision
  7's additions.
- Any merge path that does not pass the house hooks, or any owner gate taken by the runner.
- Adding a stage, gate or edge to the factory beyond `x-runner` rows.
- Retiring `coordinator-start`, the dispatch skill or the old foreman's legacy branch.
- Sending build text to a third-party service, including Jev.
- Writing under `~/.config/foreman`.

## Decisions for the owner

None open. The owner answered all six (D1 to D6), and they are decisions 34 to 39.

## Left to the builder

- Elixir module layout, supervisor tree and process names.
- Key names under `x-runner`, within decision 12's shape, and how rows that share an edge are grouped.
- Timeout values. Every command and every agent wait has one. Agent timeouts sit under each worker
  file's `x-house`.
- The poll interval, default 60 seconds.
- Exact terminal line text and `foreman tally` output, within decision 16's shape.
- Packet layout per worker, within decision 18's contents.
- How the release is built and installed beside the checkout, as long as the terminal never runs from
  the checkout.
