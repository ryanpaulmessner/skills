# Keep build reports out of your conversation

**Split the sessions.** Talk to Chat while the coordinator reviews a build or waits for a gate. Ask "Why hasn't the export shipped?" and Chat can read the pull request without waiting for that gate. You still decide in docket.

| Choice | Cost | What you still lose |
| --- | --- | --- |
| Two sessions per repo | Another session and a reliable way to pass records between them | Chat may know that you asked for a stop before it knows the build stopped. |
| One session with scripted close-out | Run gates and installs in the background. Resume on completion. | Chat no longer waits on those commands, but reviews and build questions still interrupt the conversation. |
| No change | No migration or extra session | You wait behind close-out and search through reports for answers. |

Choose scripts alone if waiting is the only problem. You also described losing answers between reports. The split keeps reports out of chat even when ten builds finish together.

## 1. Give each action one writer

| Writer rule | Cost | What can go wrong |
| --- | --- | --- |
| A. By record kind. Chat files all tickets, notes and questions. The coordinator handles steps and execution. | Each build question needs a loop request and a receipt from Chat. | If Chat is down, you never see the question until it returns. |
| B. By source. Chat records your conversation. The coordinator records build and close-out needs directly. | Both roles must check the same open records before filing. | Both may ask the same thing if they check and write separately. |

**Use B.** The coordinator can file a build question in docket while Chat is offline. Drop loop requests and their receipts. Keep `builds/<id>/loop.md` for the coordinator's build state and instruction outcomes.

| Action | Writer | What the other role writes |
| --- | --- | --- |
| File work you request | Chat | Link the ticket in the loop |
| File work found during a build or review | Coordinator | Link the existing ticket in chat |
| Note your instruction | Chat | Record the outcome in the loop |
| Note a build or close-out fact | Coordinator | Cite the note in chat |
| File a question raised by your conversation | Chat | Link the question in the loop |
| File a question raised by a build, design or close-out | Coordinator | Point you to the question in docket |
| File a lesson from your correction | Chat | Link the lesson in the loop |
| File a lesson from build work | Coordinator | Cite the lesson in chat |
| Create a step | Coordinator | Note with what only you can do and what to expect |
| Hold | Coordinator | Note with the missing fact or stop request |
| Release | Coordinator | Note pointing to new evidence |
| Claim or update work status | Coordinator | Note correcting scope or status |
| Write a brief and launch | Coordinator | Ticket or scope note, never a Go mark |
| Send to or interrupt a build | Coordinator | Instruction or stop note |
| Review close-out | Coordinator | Note pointing to evidence or a concern |
| Publish a change or design images | Coordinator | Note requesting review of a version |
| Merge | Coordinator | Note requesting a status check only |
| Install and verify | Coordinator | Note with the target and constraint |
| Retire | Coordinator | Note identifying leftover resources |
| Close a ticket or epic | Coordinator | Note with acceptance evidence or a gap |
| Publish a records pull request | Coordinator | Note naming records to include |

The source is where the need first arose. Discussing a build question in Chat never transfers it. Before filing, either writer checks the ticket's open questions, steps and pulls. Reuse the matching record. Check and file local asks under one checkout lock. For a remote pull, reserve the ask under that lock before posting. Replace the reservation with the URL on success. If a write or lookup is uncertain, reconcile before retrying. Never copy an ask to recover a missed notice.

Use the same lock for local record edits, snapshots and sync. Reread under the lock. Never hold it through review, network waits or gates. Split long sync operations into fetch and local apply. Preserve newer notes when applying a snapshot. Move the claim from `skills/dispatch/brief-template.md:30` to the coordinator after startup confirmation. Reserve the launch in the loop first. Pi builds write only their worktree and assigned reports. They never push.

Only you set Go, change limits, answer or reopen questions, complete steps and approve pulls. A decision gets one question. A task only you can perform gets one step. An open pull request already asks for approval. Never add a parallel owner hold or a merge question.

## 2. Write first, wake second

Chat files a ticket for new work you request. For existing work it appends a note with a unique ID, the instruction and its target. Chat reads back the record before saying "recorded". The coordinator reads the ticket and notes, not a forwarded chat message. It records the outcome against the ID in the loop. Chat can now distinguish "recorded", "seen" and "done".

Wake on startup, a build event, a docket notice or a change to a ticket or linked ask. Add a local watcher for both roles. Send only a repo and record ID. Coalesce repeats. Reconcile on restart and on a periodic safety check even with the docket window closed. A notice can go missing. An ordinary note need not change the Go queue. See `docket --skill`, coordinator wakes and answer delivery.

On every wake, read pending instructions first, including held and active tickets. Then check Go, capacity, design, holds, asks, current reports, pull heads and live terminal labels. Check linked answers even if docket notified Chat as the original asker. Pause on a reopened question. Verify a completed step and replan if you cannot do it. Never infer approval from a wake. If a read fails, leave the affected action pending.

### When you say "stop that build"

Chat identifies the ticket and build round. If two builds match, Chat files one clarifying question and interrupts neither. Otherwise it writes a stop note and wakes the coordinator's stop handler immediately. That handler runs independently of slow gates, under the coordinator role alone.

1. Block further work for that round. Recheck the loop, live address, ticket label and worktree. Never interrupt a replacement by mistake.
2. Interrupt the matching turn, check the native status and any running jobs, then record the hold and observed result. Keep the worktree. Stopping is not abandoning.
3. Chat says "stop requested" until it can read confirmation. If the coordinator is down or the target is uncertain, show the unresolved stop and the last known address. You can intervene in Herdr. Chat never takes over.

Check for pending stops before launch, send, push, merge and install. Serialize each local decision to start with the stop check. A remote operation already submitted may finish. Report what happened and block the next action. A later resume note requires a fresh check of all guards.

## 3. Stop each session for a different reason

Today both Stop checks use `coordinator_root`. A configured main checkout can qualify even with a different role label. A new label alone would still send Chat to clear stalled work. See `~/.claude/hooks/coordinator.py:40-67`, `stalled-go.py:85-96` and `recorded-asks.py:97-109` in that folder.

Resolve `HC_TERMINAL_ID` with `hc get`. Require a live, unique role and matching main checkout. Reject build and scratch labels first. Never infer either role from the folder alone. On missing or conflicting identity, allow reads, report the gap and refuse role writes. Keep global notices separate.

| Role | When the turn can end |
| --- | --- |
| Coordinator | Run `stalled-go`. Account for Go, stale holds, stopped builds, reports and pending instructions. Record the blocker or next action. A real wait can end the turn. No owner chat. |
| Chat | Run `recorded-asks`, not `stalled-go`. Answer from evidence or name the missing read. Save instructions and link any ask to its one record. Report failed saves as unsaved. Never wait for a build to finish. |

The current stalled check can block on stalled tickets, stale holds and unreported builds. The ask check inspects question-like text, successful Bash calls in the transcript and open IDs. See `~/.claude/hooks/stalled-go.py:110-158` and `~/.claude/hooks/recorded-asks.py:53-109`.

Replace transcript guesses with shared checks of record receipts, including steps and open pulls. Check each writer's asks at creation too. Apply the same policy at turn end in pi and Claude Code. Keep owner and approval guards on all roles. They check command targets, writes and the approval pin, not who should run dispatch. See `~/.claude/hooks/docket-owner.py:224-257,596-667` and `~/.claude/hooks/merge-approval.py:56-68,152-170`.

## 4. Script the checks, keep the review

Paths below are under `skills/dispatch/scripts/` at `408db584`. The coordinator decides what to build, writes briefs, reviews evidence and the combined diff, resolves conflicts or sends fixes back, and decides what can close. Scripts enforce the order so a restart need not rely on chat history.

- **Launch.** Keep the capacity, Go, hold and design checks, labelled pi launch and startup confirmation in `launch.py:590-641,656-671`. An uncertain start needs inspection, never a blind retry. Keep the board read in `go-state.py:202-236`.
- **Publish.** `closeout.py:270-299,304-344,379-420,861-867` already merges the base into the branch, adds documents, runs supplied gates, checks the tip and base, pushes and opens or updates a pull. Require the full repo and ticket gate list on that combined tree. Run it in the background. Save results against base and tip. If either moves, review and gate again. A failed gate stops publication.
- **Merge.** `closeout.py:466-518` validates approval and prints a pinned command. It does not execute the merge. Keep that boundary. After you select **Approve** on **Pull requests**, script the fresh checks of repo, base, checks, GitHub head and `docket pull show` receipt. Require the reviewed, gated head. Align the printed command with the explicit repo form below. The coordinator runs it alone through the guard. Never use `--auto`. A new head needs your new approval. A send-back starts a fix round.

```text
gh pr view <number> --repo <owner/name> --json headRefOid
```

```text
gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>
```

- **Install.** After verifying the merge, run only the repo's predeclared, authorized install and smoke check at the verified revision. Record target and SHA. Skip if none applies. If the result is uncertain, inspect before retrying. On failure leave the ticket open and preserve evidence. Never merge again to retry an install.
- **Retire.** Keep the merge check, ticket decision and resource cleanup in `closeout.py:601-612,668-717,861-867`. Keep direct question, step and note creation in `closeout.py:638-666,695-708`. Apply the same open-record check as Chat. If a decision remains, keep the ticket open and verify the ask before cleanup. Publish records separately at epic close or handoff, with the same approval rule and no product install.

## 5. Find the pair in Herdr

Use one pair per active repo. One global Chat saves sessions but makes "stop that one" ambiguous across repos. Put `<repo>-chat` and `<repo>` in the same `herdr.space`. Focus Chat for conversation. Keep `role=coordinator` for the loop and add `role=owner-chat` for Chat. Neither is the human owner. Leave `role=global-coordinator` for notices only.

Match machine, resolved main checkout and role, not a display name. Reuse the live match. Refuse duplicates. After a restart, recover from records and verify build addresses before sending. Herdr owns live sessions. Docket owns the work and decisions.

`coordinator-start:63-92,168-189,215-224` looks up roles and launch folders and starts Claude with role and optional space labels. Make launch and resume work with pi too. Remove the Claude assumption in `skills/dispatch/brief-template.md:6` and the fixed attribution in `closeout.py:29-30,282-288`. Keep rules in skills, `AGENTS.md` and hooks, never vendor memory.

`orient` reads the same evidence for both roles. Show both addresses, observation time, parked repos and unknowns. For Chat, lead with your outstanding decisions, pending instructions, what changed and one next action. For the coordinator, lead with unhandled notes, live builds, missing reports, holds, slots, review and install state, unpushed branches and stale previews. Report only. After the scan, file discoveries by source.

## 6. Let Inbox keep the answers

You picked **Inbox** in `docket-q-89c27a7be9404517` for `docket-y88`. That design gives messages their own tab. It owns unread, save, dismiss and restore. Reading or dismissing a message never advances work.

Chat gives you the short answer now and files the durable answer once, with your question. The coordinator alone files build findings and optional things to try. It uses records only. Chat links an existing message instead of copying it. Keep progress and raw reports out of Inbox. If work depends on your action, use the original question, step or pull instead. Until Inbox ships, use the ticket note for durable information. Do not build another inbox.

## State and flow views

Data: skipped. No table or column changes. UI: skipped. No page changes.

### Now

```mermaid
stateDiagram-v2
    [*] --> Launching
    Launching --> Working: confirmed
    Launching --> Failed: unconfirmed
    Working --> NeedsCoordinator: blocked or missing report
    NeedsCoordinator --> Working: answer sent
    Working --> Reported: report and file
    Reported --> Review: start checks
    Review --> Working: fixes
    Review --> Closed: publish and clean up
    Working --> Failed: error
    Failed --> Working: recover
```

Source: dispatch lifecycle, `skills/dispatch/SKILL.md:27-43`, and startup guards, `skills/dispatch/scripts/launch.py:348-367` at `408db584`. This view follows one build. It omits abandonment.

### Proposed handoff

The new state belongs to an instruction, not the ticket. Green adds a state. Amber changes who acts. The build lifecycle above stays separate.

| From | Event and guard | To and effect |
| --- | --- | --- |
| New | Chat reads back a saved ID | Pending. Wake the coordinator. |
| Pending | Stop or unresolved requirement | Paused. Stop first or file the missing ask. |
| Pending | Checks pass | Acting. Record the attempt before the effect. |
| Acting | Stop, failure or uncertain outcome | Paused. Inspect before retry. |
| Paused | Cause resolved and safe to retry | Pending. Read the records again. |
| Acting or Paused | Result verified | Done. Record evidence for Chat. |

Ignore duplicate wakes and completed IDs. Reject other transitions. An unverified save stays New. A confirmed stop completes the instruction but leaves the build held.

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Pending: saved
    Pending --> Paused: stop or blocked
    Pending --> Acting: checks pass
    Acting --> Paused: stop or uncertain
    Paused --> Pending: safe retry
    Acting --> Done: verified
    Paused --> Done: verified
    classDef added fill:#dcfce7,color:#142
    classDef changed fill:#fef3c7,color:#421
    class New,Pending,Paused,Done added
    class Acting changed
```

Source: proposed table above. Formal check recommended before implementation. No duplicate wake may repeat an effect. No pending stop may lose to a later start. No merge may use approval for another head.

### An ordinary instruction

```mermaid
sequenceDiagram
    actor You
    participant Chat
    participant D as Docket
    participant C as Coordinator
    You->>Chat: Change the export date rule
    Chat->>D: Save instruction and verify ID
    D-->>C: Pending ID via watcher
    C->>D: Read scope and guards
    alt Safe to act
        C->>D: Record attempt
        C->>C: Apply and verify
        C->>D: Record result
    else Decision missing
        C->>D: Pause and check open asks
        C->>D: Reuse or file one build question
        You->>D: Answer
        C->>D: Verify answer and retry checks
    end
```

Source: proposed handoff table. A scope change that needs a new Go or design pick waits for it.

### A stop during a gate

```mermaid
sequenceDiagram
    actor You
    participant Chat
    participant D as Docket
    participant C as Coordinator
    participant B as Build
    You->>Chat: Stop the export build
    Chat->>D: Save stop note and read it back
    D-->>C: Pending ID via watcher
    C->>D: Read note and loop, pause work
    alt Identity matches
        C->>B: Interrupt and verify
        C->>D: Record hold and verified stop
    else Target uncertain
        C->>D: Keep paused and record the gap
    end
    Chat->>D: Read result
    Chat-->>You: Confirmed stop or still pending
```

Source: proposed stop rule in section 2. A missing wake leaves the request pending for reconciliation.

## A day with the pair

1. You tell Chat, "Add an export for this month's invoices." Chat files the ticket and shows you the ID. You mark Go in docket. The coordinator checks capacity and launches a pi build.
2. The build asks which date defines the month. Chat is offline. The coordinator checks open asks and files one question in docket. You choose invoice date in docket. The coordinator checks the answer and sends it to the build.
3. The build sends its report path. The coordinator reads the file, checks the diff and runs the combined gates. You reopen Chat and ask why the export is not ready. Chat reads the record and says the checks are still running.
4. The gates pass. The coordinator opens the pull request. You try the export and select **Approve** for head A. The coordinator verifies A and merges it. If the head had moved to B, the coordinator would wait for approval of B.
5. The coordinator verifies the merge, installs if required, checks the result and retires the build. Chat can now tell you which revision shipped.
6. You correct Chat: "I meant the last complete month, not the current month." Chat files a linked correction ticket and a lesson about checking date examples. The coordinator leaves the shipped record intact. The correction needs its own Go and pull approval.

## Your choices

1. Split the sessions, script close-out in one session, or change nothing? I recommend the split so you can talk during a review.
2. Should every question go through Chat, or should each role file its own? I recommend B, by source, so closing Chat never hides a build question.
3. One Chat per active repo or one for all repos? I recommend one per repo so "stop that build" has a narrower target.
4. Try it first in skills or docket? I recommend skills. Test a restart and an offline Chat before changing the busier docket workflow.

## Follow-up tickets for the split

- **Check the handoff model.** Test duplicate wakes, interrupted writes, stop races and stale approvals before enabling writes.
- **Start and find a repo pair.** Add role discovery, pi support, recovery and both orient summaries.
- **Separate the guards.** Enforce the writer table and role-specific end conditions in both clients.
- **Prevent duplicate asks.** Serialize checks and writes across roles. Test the same decision arriving from both sources.
- **Record instructions and recover missed wakes.** Track note IDs and outcomes. Test the urgent stop path.
- **Keep build work independent of Chat.** Move claims to the coordinator. Test questions, lessons and retirement with Chat offline.
- **Run close-out without blocking chat.** Bind gates to the combined tip, keep the guarded merge separate and verify installs.
- **Connect Inbox and trial the pair.** Check a busy day against the chosen docket-y88 design, including a coordinator restart.
