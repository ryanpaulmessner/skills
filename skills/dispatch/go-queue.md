# Go queue (docket)

Check holds and ownership first. Apply **Owner asks** in `SKILL.md` even if the queue is empty. Go means work it: say how, never why it doesn't fit.

For `docket ready --go` and `docket stalled` throughout dispatch, use `--scope <epic>` from your coordinator’s `hc get` labels. Without a scope, use `--scope repo` when an initiative coordinator is live in this checkout. Read plain `docket ready` and `docket capacity --json` without scope flags. Keep only scoped unclaimed IDs in the shared `next` order for regular launches. `go-state.py` and `launch.py` read the labels themselves.

## Holds and ownership

- `stale_claim: true` in ready or `claimed, nothing running` in check: before launching, confirm nothing else owns the ticket (`hc ls --all --label ticket=<id>`, its `builds/<id>/` documents), then reset it yourself with `docket update <id> --status open` and a `docket note` saying why. Do not ask Ryan to approve or run that edit.
- For each `stale_holds` entry **this turn**, run the command, preview or check yourself if possible, verify directly (installed version, `hc get`, PR) and act, or file a step or question and release the hold. Never just report waiting. If an open pull request, question or step already covers the ask, release the redundant owner hold without creating another ask.
- `stale_holds` entries with `pull_request_approved`, `question_answered` or `step_done` are settled, not waiting on Ryan. Act this turn: for an approved pull request, run `closeout.py approved` and merge only with the printed command; for an answered question, read `docket question show <id> --json` and apply or relay the answer; for a done step, read `docket step show <id> --json`, verify the result, then resume the ticket named in `then`. Never report these as waiting.
- `go_outside_queue`: tell Ryan in one line what blocks each ticket or why it’s deferred and what you’ll do. For a stalled `root`, include `why` and place the hold on the root.
  Open tickets docket accounts as `blocked_by` approved work need no line to Ryan and no hold.
- If the acceptance criteria need a decision (e.g. a dependency no longer exists), in addition to any Go queue hold, propose the way to make it happen, or a rewrite of the acceptance line, as one `docket question new --ticket <id> --kind choice` with a recommendation.

## Build

Build without asking again. Run `docket capacity --json` in-repo before and after each launch. Start only `unclaimed` or `granted` IDs in `next`, or with a finishing job’s grant in `granted` (a granted slot lapses after ten minutes, so start it promptly), except for design rounds with available capacity per `launch.md`. Null `remaining` grants no slots. Null `running`: Herdr unreadable, retry. Never set Go or limits.

### Slots

Leave capacity waits (`waiting_for_slot`) to docket; no hold or owner step. `global limit unset`: tell Ryan once in one line nothing can launch until he sets a build limit.

### Hold

Hold for facts or tickets: `docket hold <id> --reason "<plain words>"`, not `docket stage`. Keeps Go; no owner flag. Recheck each wake; release ended holds (`docket release <id>`) before launch even if in `next`.

- An open pull request, question or step counts as waiting on Ryan. Never add another or an owner hold.
- Ryan will run the commands himself: give him one run sheet with `docket step create` on the ticket. Set `--machine` for another machine, `--report` for what to send back and `--note` for how to undo. Then repeat `--action '<what to do>' --run '<command to copy>' --expect '<expected result>'` once per command, in order.
- Only a fact from Ryan, nothing for him to run and no open ask: `--waits-on owner`. The reason is Ryan’s action: write his instruction, not your note. For re-scope or other facts omit `--waits-on`.
- Configured repo’s open ticket: `--waits-on <ticket-id>`. Check refusals; if closed, build. Settled closure ends waits. Two tickets, one build: label primary, hold other with `--waits-on <primary>`.

### `needs_design` by `why`

- `missing` or `incomplete`: keep the `design` label and launch a design round first per `launch.md` (`Design round: mockups only`). On `[<ticket> images]` follow `closeout.md` (none arrives where pictures stay local). After retirement file the `--kind design` question with its images per `to-tickets`. Wait for Ryan’s pick before the real build.
- `not_approved`: read Ryan’s answer, revise and re-propose with `--supersedes`.
- `pending`: wait. The question is the ask; no hold or step.

## Wake-ups

- Each `unreported` is a report. Follow `closeout.md`.
- For each `needs_attention` or `skipped` entry **this turn**, `hc read <terminal>`; for `skipped` also check the PR yourself. Take the report, answer or raise the question, or handle the error per `models.md`. Never launch a second build.
- For each `finished_epics` entry follow `closeout.md` step 7 now.
- On `[dispatch] recheck: ...`, re-read live state (`go-state.py` and `docket ready --go --json`) before acting; `recheck.py` only wakes and never claims, releases, or launches.

## Next Go

If `go-state.py` reports `board: empty` (even with hidden marks):

1. Search open tickets first for coverage of steps you repeated by hand, apparently legitimate actions a guard or tool refused, and unresolved “Not verified” or remaining-work lines from reports closed since the last sweep.
2. Use `docket new` this turn for each missing item. Include all seven approval parts in **each** ticket body per `tickets` → Docket approval parts: `For you`, `Why now`, `Touches`, `Leaves alone`, `How to check`, `Risk or cost`, `Visual change` (Yes or No).
3. For new or already-ready unapproved tickets, give Ryan one line per ticket and recommend which to approve first. Only launching needs Go. If there’s nothing to file or recommend, say so once and stop.

## Final check

End each wake by rechecking pickup and labels: every `docket ready --go --json` ID (direct or epic) building (`ticket=<id>`), held, `waiting_on_you` (its open question or step is the ask), `in_review` (its open pull request is the ask), `waiting_for_slot` or `needs_design/pending`, none `unclaimed`. A ticket whose pull request is open is in review (`docket stalled --json`) even where an older docket's queue still calls it `unclaimed`: launch nothing for it and add no hold.
