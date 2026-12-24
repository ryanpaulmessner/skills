---
name: dispatch
description: "Coordinator only: use for build sessions, build questions or reports, and build close-out."
---

<!-- house: own -->

# Dispatch

Coordinators and builds run in Herdr with a separate worktree per build. The coordinator runs Claude Code, Pi or Codex; builds run in Claude Code by default, or in Pi, Codex or `agy` with `--model` ([models.md](models.md)). Read `hc --skill` before driving terminals, and the relevant command's `--help` for syntax. Use native `hc` status and messages, not output markers. Do not use a herdr-core template: the model is chosen per build and can change during it.

Use `tickets` → Ticket tool for `$TICKETS`. After owner approval follow `tickets` → Onboard a repo in the main checkout; only Ryan adds it. Dispatch never migrates repos or starts tracker services. Subagents require explicit user request.

Set `D` to the absolute path of the scripts directory beside this file. `coordinator-start [repo-path]` starts or focuses the repo's coordinator. Add `--pair` to start or reuse both roles and focus owner chat (`chat.md`). Add `--issue <ticket>` to start or reuse one chat about one ticket (`issue-chat.md`). For `coordinator-start --global`, follow `global.md` instead.

New sessions default to Claude Code even from a Codex shell. Select roles independently with `--agent` and `--chat-agent` (`claude`, `pi` or `codex`). For example, `coordinator-start --pair --agent codex <repo>` starts a Codex coordinator with Claude chat. The `coordinator-start-codex` wrapper defaults both roles to Codex. Explicit flags override either default. Both launchers reuse live roles and resume compatible sessions when possible.

Where harness and repo rules allow, the coordinator publishes reviewed work through `closeout.py publish`. The PR itself asks for approval. Never file an owner step for routine publication. Where either reserves publication for the owner, stop at a local branch and PR draft, and never push or merge there, even with a receipt or printed command. Never force push or push main, master, the default branch or the work branch. **Never file a question to merge or approve a PR**, including `--pull` or a URL as evidence. Only docket’s Approve authorizes the current PR head. Never merge without the pinned command printed by `closeout.py approved`.

- Before discovery or launch (`[docket] ready: <ids>`), read `launch.md`. For a build, use `launch.py go <ticket> --name <ticket-id>-<slug> --branch <branch> [--model <model>] --from <fills-file>` instead of separate prepare, fill and start commands. The full name is limited to 32 characters. Use those steps for recovery only; inspect an attempted launch before retrying.
- Before acting on `[<ticket> report] <path>` (including filing follow-ups), close-out, PR approval or merge, read `closeout.md`.
- `[<ticket> question] <path>` is a build's question file, written because its `hc send` was refused: read the file at that path as you would a report.
- Before model selection, switching, failure handling or a fix round, read `models.md`.
- On coordinator restart or a build stopped without a report, read `recovery.md` before acting.

## Factory

The flow is [factory/factory.yaml](../../factory/factory.yaml): its stages, their order, when each is entered and left, and its gates (Go, design question, Approve). Dispatch keeps only the procedures those stages name. A build's stage is the last `Stage log` line in its `loop.md` (docket's `stage` field matches). Follow that stage's `prompt` and the `when` of its next edges.

A repo's own differences live in its main checkout's `.factory/imports/house.yaml`: an OFS import of this factory, with `x-house` notes each tied to a stage. At startup run `python3 "$D/repo_factory.py"` there and apply each note at its stage. No file means the shared factory alone applies. `launch.py prepare` and `go` refuse while the file is invalid: fix it, checking with the same command.

`launch.py` and `closeout.py` log every stage change and event they cause through `loop_record.py`. Log by hand only what no script sees, from the main checkout:

### Stage-log commands

- **Hold a launched build:** `python3 "$D/loop_record.py" event TICKET hold --cause CAUSE --state STATE --fact 'what happened and where' --foreman "$HC_TERMINAL_ID"`. Use the interrupted runner state, or the logged factory stage for a coordinator-run build. Causes: `missing-rule`, `timeout`, `result-unknown`, `agent-failed`, `launch-failed`, `install-failed`, `usage-limit`, `rebuild`, `owner`.
- **Resume after a hold:** `python3 "$D/loop_record.py" event TICKET recovery --outcome resume --resume-at STATE --reason 'why it can resume' --evidence 'what confirms it' --foreman "$HC_TERMINAL_ID"`. Use the hold's interrupted state (or the hold row's stage for an older hold without `state`). The runner clears the hold only if the resume matches its interrupted state.
- **Other recovery:** `python3 "$D/loop_record.py" event TICKET recovery --outcome OUTCOME --reason 'why' --evidence 'what confirms it' --foreman "$HC_TERMINAL_ID"`. Use `owner` when a question or step is filed, or `abandon` after the owner decides to abandon. Neither takes `--resume-at`.
- **Link a recovery agent to a hold:** `python3 "$D/loop_record.py" event TICKET hold-recovery --hold-index N --recovery AGENT_ADDRESS --foreman "$HC_TERMINAL_ID"`. Count `- Stage log:` lines from 1 at the top of `loop.md`, including older builds on this ticket. If the agent's address is already known when logging the hold, add `--recovery AGENT_ADDRESS` to `hold` instead.
- **Switch models by hand:** `python3 "$D/loop_record.py" event TICKET fallback --reason 'why' --evidence 'old and new model' --foreman "$HC_TERMINAL_ID"`.
- **Raise a stopped build:** `python3 "$D/loop_record.py" event TICKET needs-coordinator --reason 'why' --evidence 'what shows it' --foreman "$HC_TERMINAL_ID"`.
- **Move a stage by hand:** `python3 "$D/loop_record.py" stage TICKET --to STAGE --reason 'why' --evidence 'what confirms it' --foreman "$HC_TERMINAL_ID"`. Use `--to end` when Ryan abandons the build.

Never set `docket stage` yourself. A step the factory has no edge for is logged `off-graph`, not refused. If a script warns `stage log not written`, the warning names the stage it could not log; the process retries it at its next step. At exit the script prints the commands for stages still unlogged: run the commands it prints, in order, before the next procedure. `loop.md` never rides the build's pull request; it rides the records pull request (`closeout.md` step 9). `python3 "$D/loop_record.py" tally` reports phase-1 progress.

## Small changes

**Small**: one area, under about 100 changed lines outside tests, no change to how a shared script behaves for other repos. Batching: `tickets`.

List exact gate commands by path in every brief’s **Done when**. The builder records them with `closeout.py gate`; pass the same commands in order to `publish`. Only the coordinator marks a brief `Small` there. After review, copy a small build’s report to `pr.md`, strip `## Review notes` and edit.

## Observe and steer

Use `hc wait --children any` for the next child's news, `--children all` when all results are needed, or `hc wait <address>` for one build. One wait per tool call; end the call to receive messages. A timeout is a check-in, not failure. Continue useful work or return control; do not sleep, poll, or loop waits. Pi reports status natively; `done` signals a turn end, not an accepted report. `--output` matching is for programs, not build completion.

This is the coordinator's state machine. `closed` includes cleanup, not just a passing review.

| From | Event / guard | To | Coordinator action |
| --- | --- | --- | --- |
| — | `hc run` returned with the brief as a pi argument | launching | Confirm native startup within 60 seconds. |
| launching | Live and working or turn >= 1 within the startup window | working | Argument delivery confirmed; observe the build. |
| launching | Exit or no native startup confirmation by the deadline | failed | Read the terminal to diagnose; never blindly resend. |
| working | Blocked status or question received | needs coordinator | Read and raise to Ryan in this same turn; log the `needs-coordinator` event (**Factory**). |
| working | Done status, unless both a report message has arrived and the report file exists | needs coordinator | Read and raise in this same turn; request the missing report; log the `needs-coordinator` event. |
| needs coordinator | Coordinator sends Ryan's answer | working | Confirm delivery, then wait for the next turn. |
| working | Report message received and briefed report file exists | reported | Read the file; the message is only a prompt to read it. |
| reported | Coordinator starts close-out | in review | Run the Close out checks. |
| in review | Review returns findings | working | `launch.py round <ticket> --from <findings-file>` sends the next brief. Write `## This round` and only the fills that change; the rest carry over. Count the fix round. |
| in review | Review passes and commit is authorized | closed | Complete publication/closure policy and cleanup in Close out. |
| working, needs coordinator | Error, exit or usage limit | failed | Read the failure; on a usage limit run `launch.py fallback <ticket>` per `models.md`, otherwise ask Ryan. |
| failed | Coordinator continues it with a model or fix | working | Confirm continuation; update the loop record. |
| Any except closed | Ryan explicitly abandons it | closed | Record remaining work and clean up owned resources. |

**Owner asks (docket).** Each turn record all asks, including builds and prior chat. Use the closest ticket/epic; new chore only if none fits. Chat: link new/changed IDs once, one per line, no repeats. One ask, one record. Say what to open, do and expect; no ticket shorthand.

- Decision: `python3 "$D/ask.py" question <id> --kind choice` (yes/no: `--kind confirm`) with `--title`, `--ask`, choice options and `--recommendation`.
- Only Ryan can do, try or run, or he takes over: `python3 "$D/ask.py" step <id> '<instruction>' --then 'Resume <id>: <next action>'` (never chat text only). When he takes over, first read [go-queue.md → Hold](go-queue.md#hold) for the run sheet fields.
- PR: neither. Use Pull requests (Close out step 6).
- An open pull request, question or step is already the ask; to add a different ask, withdraw the open question or step and file one ask covering both. Never add a second ask or an owner hold beside it. A model or harness question holds only the ticket(s) it decides (`docket hold <id> --reason "<plain words>" --waits-on <question id>`); never hold unrelated Go tickets.
- Never set Go, change build limits or answer for Ryan.

Raise **needs coordinator** to Ryan in the same turn per **Owner asks**; the app's badge alone is insufficient. Before listing a pull request, question, step or Go as waiting on Ryan, re-read it this turn with its read command (`docket pull show`, `question show`, `step show`, `show`); if it is approved, answered or done, act on it. For a reply that continues a live build on a `resume` grant, put the message in a file and use `launch.py send <ticket> --from <message file>` per [Slots](go-queue.md#slots). Use `hc send <address> "<answer>"` for ordinary replies that do not start a granted turn. Do not force a send through a permission dialog: read it and obtain the decision first.

## Go queue and wake-ups

**Go queue (docket).** Each wake and before answering Ryan about ticket state, **read [go-queue.md](go-queue.md) before deciding what to do or say**, even for an open PR, a slot wait or an empty board. Docket prompts reads, never instructs or approves.

1. Run `python3 "$D/go-state.py" --grants` each wake and at turn end (exit 1 means unknown). Handle `pending_instructions` first, even on an empty board: read instruction and outcome notes in `docket show <ticket> --json`, not the wake. For machine-readable instruction status, use `python3 "$D/instruct.py" status <ticket> --json`. Run `python3 "$D/instruct.py" stop <ticket> <id>` for kind `stop`; for `resume` and `ordinary`, use `python3 "$D/instruct.py" outcome <ticket> <id> seen|acting|paused|done --evidence '…'` (acting before work, done after verification). Pause interrupted attempts; only after lookup use `seen` to requeue or `done` to confirm with `--evidence 'lookup …'`. After a stop, complete only an explicit resume before other work. Then run `docket ready --go --json`, `docket check` and `docket show <id> --json` for the ticket Ryan named.
2. Check holds and ownership first: `stale_claim` (verify), `stale_holds` (resolve), `go_outside_queue` (hidden marks). Apply **Owner asks** even if empty.
3. Check every pickup: `unclaimed` (Build), `building` (labels), `held` (Hold), `waiting_on_you` (existing ask), `in_review` (its PR is the ask), `waiting_for_slot` (Slots), `granted` (start or send the matching job per Slots), `needs_design` by `why` (`missing`, `incomplete`, `not_approved`, `pending`).
4. **Wake-ups:** `turn_ended`, `build_blocked`, `build_error` (stopped), `gate_stalled` (stuck gate; see `go-queue.md`). Handle `unreported` (reports), `needs_attention` (terminal or gate holder), `skipped` (PR check) and `finished_epics` (close-out) this turn. Never launch a second build.
5. Check `board`: handle `work`; for `empty` follow **Next Go** even with hidden marks. End each wake by rechecking labels and `docket ready --go --json` for every direct or epic Go ID.

**Run in parallel.** Start all buildable jobs with matching grants, even on shared files. Name running siblings in each brief. Let `publish` merge the base. Fix small conflicts and republish to gate the resolution; send larger ones back as a build round. Combine branches into one PR only when they cannot merge separately. A ticket's `blocked_by` still holds.

| Line | Read and act |
| --- | --- |
| `[docket] ready: <ids>` or `[docket] Slot granted: <ticket>, <job>. Start it by <time>.` | Apply [Go queue → Slots](go-queue.md#slots): check `granted`, start or send the matching jobs, then prepare slot waits. |
| `[docket] unparked` | Apply **Go queue**: run `go-state.py --grants` and handle grants, `needs_attention` (including `gate_stalled`), `unreported`, `stale_holds`, or ready work. |
| `[docket step <id>] done` or `cannot do` | Read `docket step show <id> --json`. If still done, verify the expected result yourself where possible, then resume the ticket named in `then`. On failed verification pause; on `cannot_do` read `reason` and replan. |
| `[docket question <id>] answered ...` | Read `docket question show <id> --json`. If still answered, apply or relay the answer. Never merge from an answer. |
| `[docket question <id>] reopened` | Read `docket question show <id> --json`. If open, pause the dependent action, notify the affected build and wait for a new answer. |
| `[docket] <repo> #<n> sent back: <reason> at <sha>` | Follow **Sent back** in `closeout.md`. |
| `[docket] <id>: the owner accepted the results` (optionally `· <next>`) | Docket already closed the research ticket. Run `docket question show <question>` from the notice's `Run:` line. Act on `<next>`: `file tickets` → propose follow-ups with `--discovered-from <id>`, each body citing `note#section`; `discuss` → raise it with Ryan this turn per **Owner asks**; `park` or no suffix → file nothing, keep the notes. See `closeout.md` → **Research results**. |
| `[docket] <repo> #<n> merged` | Verify the PR merged and inspect the checkout. Finish close-out checks and recheck **Go queue**, including **Next Go**. |
| `[dispatch] recheck: <items>` | Apply **Go queue** (`go-state.py --grants` and `docket ready --go --json`); release cleared holds and act on every `ready_to_resume`, `stale_holds`, and `unclaimed` ID. |
