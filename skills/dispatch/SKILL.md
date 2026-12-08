---
name: dispatch
description: "Coordinator only: launch, watch, steer, and close out pi build sessions in named tmux windows or panes, singly or from ready tickets across repos."
---

<!-- house: own -->

# Dispatch

You are the coordinator: you plan, brief, verify, and commit. Build work runs in a separate pi session, not in your context. The main coordinator uses one tmux window per build; epic coordinators use panes in their own window. Use Claude subagents (Agent tool, pi `subagent`) only when the user asks for them.

Scripts live in `~/dev/utils/skills/skills/dispatch/scripts/` (`$D` below). Run the scripts inside the caller's tmux session; they inherit `$TMUX`, including non-default servers such as `-L foreman`. Names are unique across build panes and windows in that session. Launch sequentially to avoid duplicate-check races.

Detect the tracker in each repo: `tickets/` means files; otherwise beads. Use the `foreman` skill's
direct ticket commands for content/status and its best-effort sender only for board events.
Ask/wait are direct, outcome-gated calls: read the `foreman` skill's approval-request section.
Agents never push. Pushes go through board requests.
With neither tracker directory, ask for user-approved `foreman adopt`; dispatch does not migrate repos.

## Dispatch one session

1. **Name the build** (window or pane). Short kebab-case from the content, ≤31 chars: `house-sync`, `cdo-trait-probe`. The marker is the name upper-cased plus ` DONE`: `HOUSE-SYNC DONE`.
2. **Write the brief** to `$(foreman doc path brief <id> --next)` and resolve its report path for the same round; see the `foreman` skill's Documents section. Fill every slot:

   ```markdown
   You are a build session in <repo> (<path>). A coordinator session dispatched you and will read your output. Work autonomously; ask only when a decision is genuinely the user's.

   ## Goal
   <one paragraph: the outcome, not the steps>

   ## Read first
   <local AGENTS.md, then the files and prior reports this work builds on>

   ## Tickets
   <ticket ids and tracker detected in this repo; start via foreman update <id> --status in_progress for files, bd update <id> --claim for beads, unless coordinator already claimed them; coordinator owns new ticket creation and closure after review and any authorized commit>

   ## Skills
   - `tdd` at these seams: <seams agreed in the spec or ticket, or "none: <reason>">
   - `verify-before-claiming` before writing the report.
   - `code-review` on your own diff against <base sha> before printing the marker: Standards and Spec axes (Spec = the tickets above), plus Risk when the diff touches persistence, wire formats, public APIs, shared config, or concurrency. Run the axes one after another in this session; spawn no subagents. Fix every Critical and Important finding, then re-run the gate.

   ## Decisions already made
   <user decisions to apply, not re-ask>

   ## Rules
   <what is off limits: commits, pushes, deploys, paths outside the repo, harness dirs>
   Stop only processes you started, by PID. Never `pkill`, `killall` or any kill by name or pattern (`pkill -f "mix phx.server"` stops every server on the machine, the foreman board and other sessions' previews too).
   A feature with states (a status, a mode, a flow with steps, a draft and published pair) is built on a declared state machine: read the `principles` skill's `state-machine-skeleton` before you write state logic. Server: a transition table as data and a pure step function. Browser JavaScript: an XState v6 machine on the newest beta (`npm view xstate dist-tags.beta`). A state decided by `if`/`case` outside the machine is a review finding.

   ## Browser checks
   <coordinator: check devserve registration before dispatch; fill this slot with the registered-app instructions below, or the existing separate-port/own-databases guidance for an unregistered app>
   For a registered app, use the `devserve` skill. For a user-facing change, start the preview yourself from this worktree with `FOREMAN_SESSION=try-it-<ticket> devserve up`; otherwise use owner `<window>`. Confirm `devserve ls --json` shows this worktree and the intended owner; report its unit, URL, database, and browser evidence. If startup or ownership verification fails, report the blocker rather than improvising a server. For user-facing work, use the `walkthrough` skill to write `builds/<ticket>/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.

   ## Build loop
   Use the `foreman` skill's best-effort sender for `foreman progress <id> "<milestone; next step>"` at milestones, once per affected ticket; warnings never block work.
   For a build-time question you cannot answer, run `foreman ask decision <ticket> --question "<question>" --option "<A>" --option "<B>" --recommendation "<A>"` directly, then `foreman wait <returned-request-id> --timeout 7200` in your shell, not through the sender and not as a question in this pane. Follow the `foreman` skill's approval outcomes: resume only with `state: answered`, using `outcome.answer` and `note`; exit 0 alone is not an answer. Keep the ID and re-wait after a timeout. Report an unavailable inbox as a blocker rather than guessing.

   ## Done when
   <checkable criteria: gate command and its expected result, tests, evidence>
   Work until every item above holds. Hand off early only near your context limit (above about 85%), at a clean, green point, with a precise list of what remains; a pure table without its executor is not a stopping point.

   ## Report back
   Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with the preview database settings; recording command, result and video path.
   Write to the supplied absolute path <report path>, not inside your worktree: what changed, evidence, review findings per axis with what you fixed and what you left open, anything else open, final gate output. Use the `foreman` skill's best-effort sender for `foreman report <id> --path <report path>` once per completed ticket; warnings never block the marker. Then print <MARKER> alone on the last line.
   ```

   `<base sha>` is `git rev-parse HEAD` in the workdir at dispatch time. For the browser-check slot, inspect `devserve ls` and the app registration using the `devserve` skill's configuration guide; an app with no running units may still be registered. Unregistered apps retain separate ports and their own databases; registering an app needs operator approval. Done when every slot is filled and the marker appears only in the last line's instruction.
3. **Launch:** `bash "$D/pi-window" <window> <workdir> <brief-file> --bead <id> [--bead <id> ...] --report <report-path> -- --model <provider/model> [pi-args...]`; use the `foreman` skill: the script records `dispatch` after launch, best-effort.
   Use the brief's ticket IDs and report path; `--bead` is the launcher's legacy flag for either tracker. Pass the chosen model explicitly. It exports `FOREMAN_ACTOR=pi` and `FOREMAN_SESSION=<window>` into pi, captures workdir/branch/base/brief, and refuses duplicate build names. Extra args go to pi (`-e <path>` loads an extension). A workdir pi has not seen (a new worktree) stops at pi's "Trust project folder?" prompt and the session waits there unseen: read the pane right after launch and answer it. Legacy calls without metadata still launch; no IDs means no board dispatch, omitted report uses `foreman doc path report <first ticket>`; no ticket or a failed lookup keeps the launcher's legacy fallback (lookup failures warn). Omitted model records `default` (not a guessed model).
   **Identity:** it starts pi with a new `--session-id <uuid>` (or the one you pass in pi-args; `--session`/`--continue`/`--resume` record none) and records the build on the board as its own session: `dispatch --name <window> --pi-session <uuid> --coordinator <your FOREMAN_SESSION>`, plus `session register --parent <your FOREMAN_SESSION>` from the build's pane. Run it with your own `FOREMAN_SESSION` set, so the build records you as its coordinator and close-out notes reach you; without it the board can only find you by your registered pane.
   <a id="billing-and-fallback"></a>
   **Billing and fallback (Ryan's standing answers).** ChatGPT models (`openai-codex/*`) use his subscription; Opus 5.5 in Pi bills as API usage. Default builds to `openai-codex/gpt-6-astra`. Choose `anthropic/claude-opus-5-5` up front for really complex slices: open design, state machine design, migrations on shared data, unknown-cause bugs across layers, permissions/brand scope, money or metric logic. Never Sonnet or Haiku in Pi.
   - **Astra usage limit, running build:** continue the same session on `anthropic/claude-opus-5-5` without asking. Switch and pin as below, send the continuation (step 5), then use the `foreman` best-effort sender for `foreman progress <ticket> "Astra limit; continued on Opus"` for each affected ticket and re-wait. The prompt-cache cost of this switch is accepted.
   - **Ask only if Opus is also limited or Ryan has said in chat/on a card to hold builds.** A hold takes precedence over automatic continuation. Leave the build intact; post the usage-limit card with the error: `foreman ask session_waiting <ticket> --reason usage_limit` where supported, otherwise a context-complete `foreman ask decision <ticket>` (wait for reset / continue after a banked reset / switch model). Follow the `foreman` ask/wait outcome rules before continuing.
   - **Astra reset reported by Ryan or a peer:** new builds return to the default above; already-running Opus builds finish on Opus. Keep the up-front complex-slice exception.
   - **Stuck review:** count completed fix rounds per ticket. After three without a clean review, run the next round on the newest Fable model `pi --list-models fable` lists (Ryan asked for "fable 5.2"; on 2026-11-16 the newest listed is `anthropic/claude-fable-5-1`), not another same-model round or a model-choice card.

   **Choosing/switching the model.** Keep the model pinned between these policy transitions; interactive Pi otherwise routes per message through Bifrost. In the existing build target (`target=:<window>`, or resolve it with `bash "$D/pi-pane" <name>`), use:

   ```bash
   tmux send-keys -t "$target" Escape C-u
   tmux send-keys -t "$target" -l "/model <provider/model>"
   # separate command, a moment later:
   tmux send-keys -t "$target" Enter
   tmux capture-pane -p -J -t "$target"
   ```

   Wait for the footer to show the exact provider/model. If the command/picker remains, read it and press Enter again only to confirm the intended model. Then send Escape, C-u, literal `/bifrost pin` **alone**, and send Enter as a separate command; `/bifrost pin <id>` can leave autocomplete open. Capture again: require `Bifrost · pinned` and the intended footer provider/model before sending continuation or review work via step 5. Do not start a new session or save a global default. A bare `LIMITED` means `pi-wait` could not read the footer identity (narrow/custom footer); inspect the session's current model before applying this policy, not its original launch model.
   **Pane mode (epic coordinators):** prepend `--pane`: `bash "$D/pi-window" --pane <name> <workdir> <brief-file> --bead <id> --report <report-path> -- --model <provider/model>`. It splits `$TMUX_PANE`'s window, tiles the panes while retaining coordinator focus, and sets the new pane's title and pane-local `@build` tag to `<name>`. Identity is the tag, never a pane index or a mutable title. `FOREMAN_SESSION` and preview ownership remain `<name>`; the existing board `--window` metadata field carries the stable `%pane-id` instead of a window name (board focusing support is tracked separately).
4. **Wait in the background:** run `bash "$D/pi-wait" <window> "<MARKER>" 7200` (pane build: `bash "$D/pi-wait" --pane <name> "<MARKER>" 7200`) as a background command, then keep working or return control; do not poll by hand. It matches whole lines only (whitespace-trimmed), so the marker quoted in the brief never counts. Exit codes: 0 `DONE`, 5 `LIMITED [provider=<provider> model=<model>]` (a provider usage or rate limit stopped the session; the error line follows; apply step 3's [Billing and fallback](#billing-and-fallback), then re-wait after continuation), 6 `BLOCKED` (pi's trust prompt is showing: answer it or trust the parent folder), 7 `IDLE` (nothing on screen changed for `PI_WAIT_IDLE` seconds, default 600, without the marker: fallback detection; read the printed last lines and check for a pending board decision before interrupting its wait. Notify the user about the board request, or recover a question that missed the inbox, then re-wait), 3 `EXITED` (pi quit without the marker: read the pane), 4 timeout (session still running: check the pane, re-wait), 2 target gone (pane lookup also fails closed on ambiguous tags). Pane waits bind the resolved pane ID at startup, so a replacement with the same name cannot finish the old wait.
5. **Follow up** through the board for build-time decisions; its waiting shell receives the answer without pane input. Use the pane for returned review work, recovery, or a new user instruction. Send the text and the Enter as two separate commands, and keep the text to one line:

   ```bash
   tmux send-keys -t :<window> -l "<text>"
   tmux send-keys -t :<window> Enter
   ```

   Read a window build with `tmux capture-pane -p -J -S -200 -t :<window>`.
   For pane builds, resolve the tag before capture or input; stop if lookup fails:

   ```bash
   target=$(bash "$D/pi-pane" <name>) || exit
   tmux capture-pane -p -J -S -200 -t "$target"
   tmux send-keys -t "$target" -l "<text>"
   tmux send-keys -t "$target" Enter
   ```
   After sending work back to a session, start a fresh `pi-wait`: it counts only marker lines printed after it starts, so the earlier marker never ends the new wait.
6. **Close out.**
   1. Read the report file; use the `foreman` skill to send `review` for each reported ticket before running the close-out checks, except a post-commit correction round (step 6.6).
   2. Re-run the repo's gate yourself, plus its per-ticket close-out check where it has one (form-engine: `.agents/skills/verify-form-engine/verify closeout <bead-id>` for each reported ticket).
   3. Check each claim against the diff and the evidence. A claim you cannot reproduce is open, not done.
   4. Run `code-review` on the slice's diff against the brief's base sha, axes one after another in your own context; no subagents unless the user asked for them. For Critical and Important findings before commit, use the `foreman` skill to send `changes` before sending work back (step 5); after commit, use the correction loop in step 6.6. Otherwise list findings as open to the user. If returning work, apply step 3's [Billing and fallback](#billing-and-fallback) to the fix-round count, wait for its new report and restart close-out; do not commit or kill that build yet.
      A slice that changes what users see is not reviewed until you have looked at it rendered: take screenshots from its preview at the widths the repo requires and run the `ux-critique` skill on them (visual lenses; `heuristic-evaluation` for a multi-step flow). A code review alone passes a screen that is unusable. Send its high-severity findings back with the code findings; list the rest as open.
      If the repo has a formal verify skill (a repo-local skill that model-checks or proves named code) and the diff touches the code it covers, run it as that skill says. A break is a Critical finding; a model that no longer matches the code is drift: name `maintain-formal-verification-skill`* to the user, and do not change the model yourself to make it pass.
   5. Commit, one commit per slice, without asking once close-out is clean: the gate passes in your own run and no Critical or Important finding is open (Ryan, 2026-10-19). Never commit on the base or default branch. Use the `foreman` skill to send `commit --sha <actual-sha>` for the tickets in that commit, only after it succeeds.
   6. **Try it, then request publication after the authorized commit.** Use the `foreman` skill's direct ask/wait commands, not the best-effort sender. For `forge = "none"`, end at commit. For publication, compare the slice against the repo's configured `try_it.paths`, using the push gate's base (open blocker PR head, else `merge_base`, else forge default) and its merge-base with the push SHA. No matching UI files means no try-it step. Otherwise:
      - Check `git -C <worktree> status --porcelain` is empty and HEAD is the committed full SHA T. Confirm the builder's preview runs this worktree at T with owner `try-it-<ticket>`; restart that owned preview if necessary via the `devserve` skill. Keep it running while Ryan tries it.
      - Use the `walkthrough` skill: review and run its seed with the preview database settings, then `walkthrough record <file> --url <preview> --out <evidence-dir>`. A failing step follows the post-commit correction loop below, like Found a problem.
      - Post `foreman ask review_ui <ticket> --url <preview> --walkthrough <file> --video <webm> --sha <T> --image <verify-run-folder>` with the card context from the `foreman` skill; wait on its request ID. If `ask review_ui --url` prints usage, post a CLI install chore to rebuild/install the newly merged CLI before retrying; this is not an accepted card.
      - Only `state: answered` with **Works** continues to push. **Found a problem — post-commit correction:** send the note to the build session through its pane (step 5), not `foreman changes`. The builder fixes and reports; the coordinator re-runs the gate and review, commits again when close-out is clean, then sends `foreman commit <ticket> --sha <new-sha>` (committed → committed). Keep the board stage committed: the report and review here are artifacts/checks, not `foreman report` or `foreman review` events. Repeat the preview/seed/record checks and post a new review card on the new SHA; never reuse the old card. For a requested live walkthrough (chat or card question), use the `walkthrough` skill; do not start one unasked.
      - Only when a preview cannot show the change, use `ask push --no-try-it "<reason>"` with why it cannot; a failed recording or unavailable CLI is not that exception.
      Read the worktree's actual branch and full SHA (`git -C <worktree> branch --show-current`, `git -C <worktree> rev-parse HEAD`); stop on detached HEAD. Name the intended remote branch explicitly, and post `ask push` for a committed ticket covering the slice. Tell the user once in chat that close-out requests are waiting on the board; ask no terminal push/PR question.
      Wait in the background with `foreman wait <push-request-id> --timeout 7200`. Once the push is `state: done`, remove its try-it preview as in step 6.8 before posting `ask open_pr` where the repo uses PRs: head = pushed destination, SHA = published SHA, base = repo/stack target, title/body = reviewed PR text. Allow the board's branch snapshot to refresh if creation refuses a newly pushed head. Wait for that request too. Default-branch pushes are only for one-off tickets without an epic; epic work uses a PR. If a matching PR already exists, inspect it rather than requesting a duplicate. When merging is the next step, post `ask merge` for its PR number and current expected head and wait through board confirmation and completion.
      **Human-merge repos** (`merge_policy = "human"`, see the `foreman` skill): push to a feature branch, never the base or default branch, even for a one-off ticket; `ask open_pr` with base = the repo's `merge_base` (or the parent PR's head branch for a stack). Stop there: post no `ask merge`. Report the PR URL to the user with "Waiting for a person to merge on GitHub" and keep the ticket open until forge sync shows it `merged`.
      Timeout/warning/decline/failure is not approval: follow the `foreman` outcome table. Keep tickets open and the waiting context available until required requests resolve; never substitute `git push`, `gh pr create`, or `gh pr merge` for the board worker.
   7. Close verified tickets under the repo's policy only after required requests resolve; closing earlier supersedes pending requests. In a human-merge repo that means after the board shows the ticket `merged` (a person merged its PR on GitHub). Files: direct `foreman close <id> --reason "<evidence>"`, then `foreman check`; beads: `bd close <id> --reason "<evidence>"`. Ticket-file status changes must also be included in an authorized coordinator commit; a board event doesn't save them to git. If closure changes need publication but no eligible committed ticket remains, report that policy blocker; do not fabricate stage events or push directly.
   8. **Remove session previews before killing the build.** The try-it preview has a separate owner: remove it with `python3 "$D/preview-cleanup.py" try-it-<ticket>` after push completion, on abandonment, or before the replacement try-it round after Found a problem (that round starts its own). While review or push is pending, retain it; cleanup by build name leaves it alone. Run `python3 "$D/preview-cleanup.py" <name>` for either mode (use the build name, not the pane ID). It selects exact `owner` matches from `devserve ls --json`, runs `devserve down <unit> --drop-db` for each (including failed/stopped previews), and re-lists to confirm none remain; other owners and main units are untouched. Run it even if the report lists no previews. A missing CLI, failed listing/drop, or remaining preview blocks teardown: keep the build and report the failure, then retry after resolving it. Quiesce browser work before cleanup; don't start new previews during close-out.
   9. Only after cleanup exits 0, tear down the build. Window mode: `tmux kill-window -t :<window>`. Pane mode: `target=$(bash "$D/pi-pane" <name>) || exit`, then `tmux kill-pane -t "$target"`. Never kill the epic coordinator's window to close a pane build.

   Done when the gate passes in your own run, every claim is confirmed or listed as open to the user, no Critical review finding is unresolved, required board requests have completed, the session's previews and their databases have been removed, and the build target is gone. If a request blocks progress, report its ID and outcome and leave close-out open.

## Dispatch from ready

1. List ready work across main checkouts under `~/dev`:

   ```bash
   python3 "$D/ready-repos.py" ~/dev
   ```

   It discovers repo-root `tickets/` or `.beads/` directories to depth 5, excluding dependency/build
   trees and checkouts whose `.git` is a file (linked worktrees). Files take precedence:
   `foreman ready --json` (uncapped); beads: `bd ready --json --limit 0` (all ready tickets).
   Output groups the
   unchanged ticket records by repo and tracker. A files-only set needs no `bd` on PATH.
   Each repo has a 30-second limit. Failed reads are reported on stderr, healthy repos still appear,
   and the script exits 1 for an incomplete scan. Report failures; do not treat them as empty frontiers,
   start Dolt servers, or fall back to beads when a files command fails.
2. Propose a table to the user: ticket, repo, window name, why it can run now. Group tickets that share files into one window. Never put two writers in the same repo working tree at once. Leave out epics, tickets that need the user live (in-game probes, logins), and tickets blocked on a decision.
3. On approval, dispatch each row as above, one brief per window.
