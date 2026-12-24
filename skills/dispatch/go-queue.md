# Go queue (docket)

Check holds and ownership first. Apply **Owner asks** in `SKILL.md` even if the queue is empty. Go means work it: say how, never why it doesn't fit.

For `docket ready --go` and `docket stalled` throughout dispatch, use `--scope <epic>` from your coordinator’s `hc get` labels. Without a scope, use `--scope repo` when an initiative coordinator is live in this checkout. Read plain `docket ready` and `docket capacity --json` without scope flags: capacity is shared. `go-state.py` and `launch.py` read the labels themselves.

## Holds and ownership

- `stale_claim: true` in ready or `claimed, nothing running` in check: before launching, confirm nothing else owns the ticket (`hc ls --all --label ticket=<id>`, its `builds/<id>/` documents), then reset it yourself with `docket update <id> --status open` and a `docket note` saying why. Do not ask Ryan to approve or run that edit.
- For each `stale_holds` entry **this turn**, run the command, preview or check yourself if possible, verify directly (installed version, `hc get`, PR) and act, or file a step or question and release the hold. Never just report waiting. If an open pull request, question or step already covers the ask, release the redundant owner hold without creating another ask.
- `stale_holds` entries with `pull_request_approved`, `question_answered` or `step_done` are settled, not waiting on Ryan. Act this turn: for an approved pull request, run `closeout.py approved` and merge only with the printed command; for an answered question, read `docket question show <id> --json` and apply or relay the answer; for a done step, read `docket step show <id> --json`, verify the result, then resume the ticket named in `then`. Never report these as waiting.
- A live `Publish queued behind …` hold needs no action even after an hour. If `go-state.py` lists it as stale and the waiter has exited, release the hold and restart the publish. A `Publishing in Herdr terminal …` hold goes stale after an hour: inspect the named terminal. Do not release a live publish's hold or start a second one. If it has exited, release the leftover hold and inspect the build before retrying (see [Serial publishing](closeout.md#close-out)).
- `go_outside_queue`: tell Ryan in one line what blocks each ticket or why it’s deferred and what you’ll do. For a stalled `root`, include `why` and place the hold on the root.
  Open tickets docket accounts as `blocked_by` approved work need no line to Ryan and no hold.
- If the acceptance criteria need a decision (e.g. a dependency no longer exists), in addition to any Go queue hold, propose the way to make it happen, or a rewrite of the acceptance line, as one `docket question new --ticket <id> --kind choice` with a recommendation.

## Build

Build without asking again. Use [Slots](#slots) to start the jobs docket grants this coordinator. Never set Go or limits.

- `map` pickups (Go'd `wayfinder:*` tickets and their map epics) are worked by the map session: don't launch, hold or count them. Hold one with `--waits-on <map id>`, never `--waits-on owner`, which files a meaningless owner step.

### Slots

1. **Start granted jobs first.** On `[docket] Slot granted` or your own read, use `docket capacity --json` in the main checkout before and after each launch (`go-state.py --grants` also lists the entries in your scope). Start or send only the job named by an unexpired grant for its ticket, even if `ready --go` still says `waiting_for_slot`. Use [Launch → Checks and recovery](launch.md#checks-and-recovery) to choose the command. For a live build's `resume` grant, use `launch.py send <ticket> --from <message file>` so the grant is redeemed before delivery. Null `running`: Herdr unreadable, retry the read.
2. **If the grant lapses, read again.** After 10 minutes unused, docket's next read records the lapse: it frees the slot, returns the job to the queue, and pauses new grants to the project. Running builds continue. Once the lapse is recorded, run `docket capacity --json` from the project's main checkout to clear the pause. Launch only on a fresh matching grant.
3. **Prepare while waiting.** For a delegated new build or mockup round without a prepared brief, write and review the fills and run [`launch.py go … --from <fills file>`](launch.md#launch-a-build-or-fix-round). If it stops waiting for a grant, confirm `prepared: true` under `waiting_for_slot` in `go-state.py` and keep the brief and worktree. If it starts, verify the terminal. Docket records slot waits for new builds, mockups and finishing jobs, including sends to live builds. Leave these as slot waits, without a hold or owner step. `global limit unset`: tell Ryan once that nothing can launch until he sets a build limit.

### Hold

Hold for facts or tickets: `docket hold <id> --reason "<plain words>"`, never `docket stage` (the stage log sets it). Keeps Go; no owner flag. Recheck each wake; release ended holds (`docket release <id>`) before launch even if a slot has been granted. For a launched build, log the `hold` and the confirmed resume using [Factory → Stage-log commands](SKILL.md#stage-log-commands) if the scripts did not log them.

- An open pull request, question or step on that ticket already counts as waiting on Ryan: never add another ask or an owner hold.
- Model or harness question: hold only each ticket whose launch depends on the answer with `docket hold <id> --reason "<plain words>" --waits-on <question id>` (never `--waits-on owner` or an unlinked reason), so docket releases it when the question is answered. Never hold unrelated Go tickets or the whole queue; launch other approved work on the next available model per `launch_model()`.
- Ryan will run the commands himself: give him one run sheet with `docket step create` on the ticket. Set `--machine` for another machine, `--report` for what to send back and `--note` for how to undo. Then repeat `--action '<what to do>' --run '<command to copy>' --expect '<expected result>'` once per command, in order.
- Only a fact from Ryan, nothing for him to run and no open ask: `--waits-on owner`. The reason is Ryan’s action: write his instruction, not your note. For re-scope or other facts omit `--waits-on`.
- Configured repo’s open ticket: `--waits-on <ticket-id>`. Check refusals; if closed, build. Settled closure ends waits. Two tickets, one build: label primary, hold other with `--waits-on <primary>`.
- Waiting for a parked repo: use `--waits-on 'parked-repo:<absolute-main-checkout>'` with the exact path whose `source` is `parked` in `docket coordinator --json`. Record it once: no owner step, request to unpark or hourly re-record. When `go-state.py` lists the ticket with `parked_repo` under `ready_to_resume`, run `docket release <id>` and resume through the normal queue.
- Waiting for a model usage limit to reset (after Ryan chooses to wait): run `python3 "$D/launch.py" hold-limit <id> <provider/model|agy:model> [--reason "<note>"] [--until <RFC3339>]` instead of `--waits-on owner` or a hand-written reason. While the model is marked in `limited.json`, `go-state.py` lists it under `limit_holds` (not stale or unreported). When the mark expires or clears via `launch.py reset-limit`, `go-state.py` lists it under `ready_to_resume` and `stale_holds`: run `docket release <id>` and resume.

### `needs_design` by `why`

- `missing` or `incomplete`: keep the `design` label and prepare a design round per `launch.md` (`Design round: mockups only`). Start it on its `design_round` grant. On `[<ticket> images]` follow `closeout.md` (none arrives where pictures stay local). After retirement file the `--kind design` question with its images per `to-tickets`. Wait for Ryan’s pick before the real build.
- `not_approved`: read Ryan’s answer, revise and re-propose with `--supersedes`.
- `pending`: wait. The question is the ask; no hold or step.

## Pending abandonments

For each `pending_abandons` entry from `go-state.py`, work from the main checkout:

1. Re-read `docket instruction list <ticket> --json` just before acting. Require the same pending `abandon` ID, ticket, brief, terminal and acceptance as the listed entry, and confirm the brief and effective terminal in the current `loop.md`. Stop if the read fails or anything changed.
2. Follow [Factory](SKILL.md#factory) to log `end` with the owner reason and question ID as evidence, then run `python3 "$D/closeout.py" retire <ticket> --keep '<reason from the instruction>' --abandon`. If that instruction already logged `end`, verify the evidence instead of logging it again.
3. Confirm retirement succeeded and the recorded worktree, local branch and build terminal are gone. Then run `python3 "$D/instruct.py" abandon-outcome <ticket> <question-id> --acceptance '<unchanged acceptance>' --detail '<verified retirement evidence>'` and require `state: handled`. If retirement cannot be verified, leave the outcome unwritten.

## Wake-ups

- For each `unreported` report, follow [Close out](closeout.md#close-out). A review saved in step 2 keeps the report off this list if it is newer than the report, regardless of round. So does a pending `fix_round` in an already-read capacity snapshot.
- For each `needs_attention` or `skipped` entry **this turn**, `hc read <terminal>`; for `skipped` also check the PR yourself. Take the report, answer or raise the question, or handle the error per `models.md`. Never launch a second build.
- For `needs_attention` with `kind: "gate_stalled"` (`closeout.py` gates time out after 30 minutes; this covers external or hung gates): read `holder.command` and `holder.worktree`. If the holder belongs to this coordinator (its own build's worktree or its own gate), inspect it and stop the hung gate process. Otherwise tell the owning coordinator with `hc send`, or raise it to Ryan. Never kill another repo's process without checking.
- For each `finished_epics` entry follow `closeout.md` step 7 now.
- On `[dispatch] recheck: ...`, re-read live state (`go-state.py` and `docket ready --go --json`) before acting; `recheck.py` only wakes and never claims, releases, or launches.

## Next Go

If `go-state.py` reports `board: empty` (even with hidden marks):

1. Search open tickets first for coverage of steps you repeated by hand, apparently legitimate actions a guard or tool refused, and unresolved “Not verified” or remaining-work lines from reports closed since the last sweep.
2. Use `docket new` this turn for each missing item. Include all seven approval parts in **each** ticket body per `tickets` → Docket approval parts: `For you`, `Why now`, `Touches`, `Leaves alone`, `How to check`, `Risk or cost`, `Visual change` (Yes or No).
3. For new or already-ready unapproved tickets, give Ryan one line per ticket and recommend which to approve first. Only launching needs Go. If there’s nothing to file or recommend, say so once and stop.

## Final check

End each wake by rechecking pickup and labels: every `docket ready --go --json` ID (direct or epic) building (`ticket=<id>`), held, `waiting_on_you` (its open question or step is the ask), `in_review` (its open pull request is the ask), `waiting_for_slot`, `granted` or `needs_design/pending`, none `unclaimed`. A ticket whose pull request is open is in review (`docket stalled --json`) even where an older docket's queue still calls it `unclaimed`: launch nothing for it and add no hold.
