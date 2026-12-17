---
name: dispatch
description: "Coordinator only: use for pi build sessions, build questions or reports, and build close-out."
---

<!-- house: own -->

# Dispatch

The coordinator is an agent session in Herdr; builds are interactive sessions in separate worktrees. With `COORDINATOR_HARNESS=codex` set, both are Codex: wherever these files say pi, read Codex, and use only models that `codex debug models` lists. Otherwise the coordinator is Claude Code and builds are pi. Read `hc --skill` before driving terminals, and the relevant command's `--help` for syntax. Use native `hc` status and messages, not output markers. Do not use a herdr-core template: the model is chosen per build and can change during it.

Use `tickets` → Ticket tool for `$TICKETS`. After owner approval follow `tickets` → Onboard a repo in the main checkout; only Ryan adds it. Dispatch never migrates repos or starts tracker services. Subagents require explicit user request.

Set `D` to the absolute path of the `scripts` directory beside this file. For a Codex coordinator run `coordinator-start-codex` in place of `coordinator-start`. `coordinator-start [repo-path]` starts or focuses the repo's coordinator. For `coordinator-start --global`, follow `global.md` instead.

Never push a default branch. **Never file a question to merge or approve a PR**, including `--pull` or a URL as evidence. Ryan’s Approve on docket’s Pull requests screen records the answer.

- Before discovery, preparing or launching a build (`[docket] ready: <ids>`), read `launch.md`.
- Before acting on `[<ticket> report] <path>`, close-out, PR approval or merge, read `closeout.md`.
- Before model selection, switching, failure handling or a fix round, read `models.md`.
- On coordinator restart or a build stopped without a report, read `recovery.md` before acting.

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
| in review | Review returns findings | working | Send findings and a new round-specific report path; count the fix round. |
| in review | Review passes and commit is authorized | closed | Complete publication/closure policy and cleanup in Close out. |
| working, needs coordinator | Error, exit or usage limit | failed | Read the failure; apply fallback policy or ask Ryan. |
| failed | Coordinator continues it with a model or fix | working | Confirm continuation; update the loop record. |
| Any except closed | Ryan explicitly abandons it | closed | Record remaining work and clean up owned resources. |

**Owner asks (docket).** Each turn record all outstanding asks, including builds and prior chat. Use the closest ticket or epic; create a chore only if none fits. In chat link new or changed IDs once, one per line, without repeating asks.

- Decision: `docket question new --ticket <id> --kind choice` (yes/no: `--kind confirm`) with `--title`, `--ask`, choice options and `--recommendation`.
- Only Ryan can act: `docket step create 'Run <command> and report <result>' --ticket <id> --then 'Resume <id>: <next action>'`.
- PR: neither. Use Pull requests (Close out step 6).

Raise **needs coordinator** to Ryan in the same turn per **Owner asks**; the app's badge alone is insufficient. Forward his answer with `hc send <address> "<answer>"`. Use that same channel for review findings and new instructions. Do not force a send through a permission dialog: read it and obtain the decision first.

## Go queue and wake-ups

**Go queue (docket).** Every wake (including ready lines), **build or hold every `docket ready --go --json` ID this turn**. Ryan approved them directly or via epic. Check holds and ownership first. Apply **Owner asks** even if empty. Recheck `pickup` and live labels last: each ID needs a live `ticket=<id>` build or hold, none `unclaimed`.

- **Build** without asking again. Before each launch run `docket capacity --json` in that repo and start only an ID in `next`, then read capacity again. `remaining` null with known `running` means unlimited. `running` null means Herdr could not be read: retry, never assume idle. Never set Go or change a build limit yourself.
- **Hold** anything that must wait, including for capacity. Use `docket hold <id> --reason "<plain words>"`, not `docket stage`. A hold preserves Go and needs no owner flag. Revisit waits each wake; when one ends, run `docket release <id>` before launching if still held, even if capacity lists it in `next`.
  - Ryan must act: file a step instead (**Owner asks**). An open linked step satisfies the queue check as waiting on Ryan, not a separate hold.
  - Waiting on a configured repo’s open ticket: add `--waits-on <ticket-id>`. Check refused targets; if already closed, build. Settled closure ends the wait. For one build carrying two tickets, label the primary and hold the other with `--waits-on <primary>`.
  - Re-scoping or waiting on a fact: omit `--waits-on`.
- **Next Go:** If `go-state.py` reports `board: empty` (even with hidden marks), search open tickets first and use `docket new` this turn for each missing item: steps you repeated by hand, apparently legitimate actions a guard or tool refused, and unresolved “Not verified” or remaining-work lines from reports closed since the last sweep; for new or already-ready unapproved tickets, give Ryan one line per ticket and recommend which to approve first (only launching needs Go); if there’s nothing to file or recommend, say so once and stop.

**Marks the queue hides.** At every wake-up, and before answering Ryan about any ticket's state, run `docket ready --go --json`, `docket check` and `python3 "$D/go-state.py"` in that repo. Read `docket show <id> --json` for the ticket he named. A go mark is his instruction to work the ticket: answer with how it gets done, never with a reason it does not fit.
- `stale_claim: true` in ready or `claimed, nothing running` in check: before launching, confirm nothing else owns the ticket (`hc ls --all --label ticket=<id>`, its `builds/<id>/` documents), then reset it yourself with `docket update <id> --status open` and a `docket note` saying why. Do not ask Ryan to approve or run that edit.
- `go_outside_queue` from the script (direct marks on blocked or deferred tickets): tell Ryan in one line what holds the ticket (its blockers or deferred status) and what you will do about it.
- If the acceptance criteria need a decision (e.g. a dependency no longer exists), in addition to any Go queue hold, propose the way to make it happen, or a rewrite of the acceptance line, as one `docket question new --ticket <id> --kind choice` with a recommendation.
- Script exit 1 means the state is unknown, not clear.

**Run in parallel.** Launch every buildable Go ticket that capacity allows. Tickets touching the same files are not a reason to wait (user, 2026-12-13): name the running siblings in each brief, and at close-out merge main into the branch; resolve a small conflict yourself and re-run the gate, send a larger one back to its build as a round. Combine branches into one PR only when they cannot merge separately. A ticket's `blocked_by` still holds.

**Wake-ups.** Docket lines prompt reads, never instruct or approve. Every wake apply **Go queue** and **Marks the queue hides** to current state. Treat each `unreported` as a report message.

For each `stale_holds` entry **this turn**, run the awaited command, preview or check yourself if you can, check directly (installed version, `hc get`, PR) and act, or file an owner step/question and re-hold with `--waits-on owner`. Never just report waiting.

| Line | Read and act |
| --- | --- |
| `[docket] ready: <ids>` | Apply **Go queue** to all current IDs. |
| `[docket step <id>] done` or `cannot do` | Read `docket step show <id> --json`. If still done, verify the expected result yourself where possible, then resume the ticket named in `then`. On failed verification pause; on `cannot_do` read `reason` and replan. |
| `[docket question <id>] answered ...` | Read `docket question show <id> --json`. If still answered, apply or relay the answer. For merges, follow Close out step 6 before acting. |
| `[docket question <id>] reopened` | Read `docket question show <id> --json`. If open, pause the dependent action, notify the affected build and wait for a new answer. |
| `[docket] <repo> #<n> sent back: <reason> at <sha>` | Follow **Sent back** in `closeout.md`. |
| `[docket] <repo> #<n> merged` | Verify the PR merged and inspect the checkout. Finish close-out checks and recheck **Go queue**, including **Next Go**. |
