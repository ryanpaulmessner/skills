---
name: dispatch
description: "Coordinator only: use for build sessions, build questions or reports, and build close-out."
---

<!-- house: own -->

# Dispatch

Coordinators and builds run in Herdr with a separate worktree per build. Codex coordinators set `COORDINATOR_HARNESS=codex` for their builds. Select an exact slug from `codex debug models`. Claude Code and pi coordinators run builds in pi, or in Claude Code with `--model claude:<model>` ([models.md](models.md)). Read `hc --skill` before driving terminals, and the relevant command's `--help` for syntax. Use native `hc` status and messages, not output markers. Do not use a herdr-core template: the model is chosen per build and can change during it.

Use `tickets` → Ticket tool for `$TICKETS`. After owner approval follow `tickets` → Onboard a repo in the main checkout; only Ryan adds it. Dispatch never migrates repos or starts tracker services. Subagents require explicit user request.

Set `D` to the absolute path of the scripts directory beside this file. `coordinator-start [repo-path]` starts or focuses the repo's coordinator. Add `--pair` to start or reuse both roles and focus owner chat (`chat.md`). Add `--issue <ticket>` to start or reuse one chat about one ticket (`issue-chat.md`). For `coordinator-start --global`, follow `global.md` instead.

New sessions default to Claude Code even from a Codex shell. Select roles independently with `--agent` and `--chat-agent` (`claude`, `pi` or `codex`). For example, `coordinator-start --pair --agent codex <repo>` starts a Codex coordinator with Claude chat. The `coordinator-start-codex` wrapper defaults both roles to Codex. Explicit flags override either default. Both launchers reuse live roles and resume compatible sessions when possible.

Where harness and repo rules allow, the coordinator publishes reviewed work through `closeout.py publish`. The PR itself asks for approval. Never file an owner step for routine publication. Where either reserves publication for the owner, stop at a local branch and PR draft. Never push or merge in those repos, even with a receipt or printed command. Never force push or push main, master, the default branch or the work branch. **Never file a question to merge or approve a PR**, including `--pull` or a URL as evidence. Only docket’s Approve authorizes the current PR head. Never merge without the pinned command printed by `closeout.py approved`.

- Before discovery or launch (`[docket] ready: <ids>`), read `launch.md`. For a build, use `launch.py go <ticket> --name <build> --branch <branch> --model <model> --from <fills-file>` instead of separate prepare, fill and start commands. Use those steps for recovery only; inspect an attempted launch before retrying.
- Before acting on `[<ticket> report] <path>`, close-out, PR approval or merge, read `closeout.md`.
- Before model selection, switching, failure handling or a fix round, read `models.md`.
- On coordinator restart or a build stopped without a report, read `recovery.md` before acting.

## Small changes

**Small**: one area, under about 100 changed lines outside tests, no change to how a shared script behaves for other repos. Batching: `tickets`.

Name gates by path in every brief’s **Done when**; only the coordinator marks a brief `Small` there. After review, copy a small build’s report to `pr.md`, strip `## Review notes` and edit.

## Observe and steer

Use `hc wait --children any` for the next child's news, `--children all` when all results are needed, or `hc wait <address>` for one build. One wait per tool call; end the call to receive messages. A timeout is a check-in, not failure. Continue useful work or return control; do not sleep, poll, or loop waits. Pi reports status natively; `done` signals a turn end, not an accepted report. `--output` matching is for programs, not build completion.

This is the coordinator's state machine. `closed` includes cleanup, not just a passing review.

| From | Event / guard | To | Coordinator action |
| --- | --- | --- | --- |
| — | `hc run` returned with the brief as a pi argument | launching | Confirm native startup within 60 seconds. |
| launching | Live and working or turn >= 1 within the startup window | working | Argument delivery confirmed; observe the build. |
| launching | Exit or no native startup confirmation by the deadline | failed | Read the terminal to diagnose; never blindly resend. |
| working | Blocked status or question received | needs coordinator | Read and raise to Ryan in this same turn. |
| working | Done status, unless both a report message has arrived and the report file exists | needs coordinator | Read and raise in this same turn; request the missing report. |
| needs coordinator | Coordinator sends Ryan's answer | working | Confirm delivery, then wait for the next turn. |
| working | Report message received and briefed report file exists | reported | Read the file; the message is only a prompt to read it. |
| reported | Coordinator starts close-out | in review | Run the Close out checks. |
| in review | Review returns findings | working | `launch.py round <ticket> --from <findings-file>` sends the next brief. Write `## This round` and only the fills that change; the rest carry over. Count the fix round. |
| in review | Review passes and commit is authorized | closed | Complete publication/closure policy and cleanup in Close out. |
| working, needs coordinator | Error, exit or usage limit | failed | Read the failure; apply fallback policy or ask Ryan. |
| failed | Coordinator continues it with a model or fix | working | Confirm continuation; update the loop record. |
| Any except closed | Ryan explicitly abandons it | closed | Record remaining work and clean up owned resources. |

**Owner asks (docket).** Each turn record all asks, including builds and prior chat. Use the closest ticket/epic; new chore only if none fits. Chat: link new/changed IDs once, one per line, no repeats. One ask, one record. Say what to open, do and expect; no ticket shorthand.

- Decision: `docket question new --ticket <id> --kind choice` (yes/no: `--kind confirm`) with `--title`, `--ask`, choice options and `--recommendation`.
- Only Ryan can try or run, or he takes over: `docket step create '<instruction>' --ticket <id> --then 'Resume <id>: <next action>'`. When he takes over, first read [go-queue.md → Hold](go-queue.md#hold) for the run sheet fields.
- PR: neither. Use Pull requests (Close out step 6).
- An open pull request, question or step is already the ask. Never add a second ask or an owner hold beside it.
- Never set Go, change build limits or answer for Ryan.

Raise **needs coordinator** to Ryan in the same turn per **Owner asks**; the app's badge alone is insufficient. Before listing a pull request, question, step or Go as waiting on Ryan, re-read it this turn with its read command (`docket pull show`, `question show`, `step show`, `show`); if it is approved, answered or done, act on it. Forward his answer with `hc send <address> "<answer>"`. Use that same channel for review findings and new instructions. Do not force a send through a permission dialog: read it and obtain the decision first.

## Go queue and wake-ups

**Go queue (docket).** Each wake and before answering Ryan about ticket state, **read [go-queue.md](go-queue.md) before deciding what to do or say**, even for an open PR, a slot wait or an empty board. Docket prompts reads, never instructs or approves.

1. Run `python3 "$D/go-state.py"` each wake and at turn end (exit 1 means unknown). Handle `pending_instructions` first, even on an empty board: read instruction and outcome notes in `docket show <ticket> --json`, not the wake. Run `python3 "$D/instruct.py" stop <ticket> <id>` for stops; otherwise use `python3 "$D/instruct.py" outcome <ticket> <id> seen|acting|paused|done --evidence '…'` (acting before work, done after verification). Pause interrupted attempts; only after lookup use `seen` to requeue or `done` to confirm with `--evidence 'lookup …'`. After a stop, complete only an explicit resume before other work. Then run `docket ready --go --json`, `docket check` and `docket show <id> --json` for the ticket Ryan named.
2. Check holds and ownership first: `stale_claim` (verify), `stale_holds` (resolve), `go_outside_queue` (hidden marks). Apply **Owner asks** even if empty.
3. Check every pickup: `unclaimed` or `granted` (Build), `building` (labels), `held` (Hold), `waiting_on_you` (existing ask), `in_review` (its PR is the ask), `waiting_for_slot` (Slots), `needs_design` by `why` (`missing`, `incomplete`, `not_approved`, `pending`).
4. **Wake-ups:** `turn_ended`, `build_blocked`, `build_error` (stopped). Handle `unreported` (reports), `needs_attention` (terminal), `skipped` (PR check) and `finished_epics` (close-out) this turn. Never launch a second build.
5. Check `board`: handle `work`; for `empty` follow **Next Go** even with hidden marks. End each wake by rechecking labels and `docket ready --go --json` for every direct or epic Go ID.

**Run in parallel.** Launch all buildable Go tickets within capacity, even on shared files. Name running siblings in each brief. At close-out merge main into the branch; fix small conflicts and rerun the gate, send larger ones back as a build round. Combine branches into one PR only when they cannot merge separately. A ticket's `blocked_by` still holds.

| Line | Read and act |
| --- | --- |
| `[docket] ready: <ids>` | Apply **Go queue** to all current IDs. |
| `[docket step <id>] done` or `cannot do` | Read `docket step show <id> --json`. If still done, verify the expected result yourself where possible, then resume the ticket named in `then`. On failed verification pause; on `cannot_do` read `reason` and replan. |
| `[docket question <id>] answered ...` | Read `docket question show <id> --json`. If still answered, apply or relay the answer. Never merge from an answer. |
| `[docket question <id>] reopened` | Read `docket question show <id> --json`. If open, pause the dependent action, notify the affected build and wait for a new answer. |
| `[docket] <repo> #<n> sent back: <reason> at <sha>` | Follow **Sent back** in `closeout.md`. |
| `[docket] <repo> #<n> merged` | Verify the PR merged and inspect the checkout. Finish close-out checks and recheck **Go queue**, including **Next Go**. |
| `[dispatch] recheck: <items>` | Re-read **Go queue** (`go-state.py` and `docket ready --go --json`) and act on every listed `ready_to_resume`, `stale_holds` and `unclaimed` ID. |
