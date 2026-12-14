You are a build session in the skills repo (/Users/ryanmessner/dev/skills-worktrees/try-it-closeout, branch feat/try-it-closeout). A coordinator session (foreman-board) dispatched you and will read your output. Work autonomously; ask only when a decision is genuinely the user's.

## Goal
Build sk-a1b: put the try-it step into the coordinator's close-out, so every user-facing change is tried by Ryan on a running preview, with a walkthrough, before its push card. The board side is already built: review cards take `--url`, `--walkthrough`, `--video` and `--sha`, and the board will refuse an untried UI push (`try_it_missing`) unless `--no-try-it "<reason>"` is given. This ticket changes the skills that coordinators and builders follow.

## Read first
- `AGENTS.md` in the skills repo; `/Users/ryanmessner/dev/utils/skills/tickets/sk-a1b.md` (in the main checkout).
- Spec `/Users/ryanmessner/dev/foreman/docs/specs/try-it.md`: decisions 7, 9, 10, 11 and 13 to 15, acceptance check 8.
- `skills/dispatch/SKILL.md` (the brief template in step 2, close-out in step 6, preview cleanup in step 6.8), `skills/dispatch/scripts/preview-cleanup.py` and `test_preview_cleanup.py`, `skills/foreman/SKILL.md` (the approval-requests table: review_ui and push rows; "Writing a card"), `skills/orient/SKILL.md`, `skills/walkthrough/SKILL.md`, `skills/devserve/SKILL.md`.
- How it went in practice (two real runs today): `/Users/ryanmessner/dev/foreman/builds/fm-uo5.1/report.md` and `/Users/ryanmessner/dev/foreman/builds/fm-uo5.2/report.md`, "Try it" sections.
- `writing-for-agents` skill before editing any SKILL.md.

## Tickets
sk-a1b (files tracker, skills repo). The coordinator claimed it. Do not create or close tickets; report new work in your report.

## Skills
- `tdd` for `preview-cleanup.py` (removal by `try-it-<ticket>` owner; `--list-stale`).
- `writing-for-agents` for every SKILL.md edit. Keep edits short; change each rule in one place.
- `verify-before-claiming` before writing the report.
- `code-review` on your own diff against 0ed745c44be2cce37afc36e91c9d4d0e27151288 before printing the marker: Standards and Spec (sk-a1b). Run the axes one after another; spawn no subagents. Fix every Critical and Important finding.

## Decisions already made
- **Order in close-out** (dispatch step 6): after the authorized commit and before `ask push`, for a change that touches the repo's UI paths: check the worktree is clean at the commit T; make sure a preview of T is running with owner `try-it-<ticket>`; run the walkthrough's seed; run `walkthrough record` (a failing step goes back to the builder like a review finding); post `foreman ask review_ui <ticket> --url <preview> --walkthrough <file> --video <webm> --sha <T> --image <verify run folders>`; wait. Works: continue to push, then remove the preview with `preview-cleanup.py try-it-<ticket>` once the push is done. Found a problem: `foreman changes`, back to the build, a new card on the new commit; the old card is not reused. A change with no UI files: no try-it step. `--no-try-it "<reason>"` only when a preview cannot show the change, and the reason must say why.
- **Builders start the try-it preview themselves**, as `FOREMAN_SESSION=try-it-<ticket> devserve up`, and leave it running; build close-out's cleanup (by build name) then leaves it alone. The brief template's Browser checks and Report back slots ask for: the preview's unit and URL, `builds/<ticket>/walkthrough.json` (per the `walkthrough` skill), its seed, and a `record` run against the preview. Screenshots stay as they are.
- **Live walkthrough** happens only when Ryan asks (chat, or a card question "walk me through it"); point to the `walkthrough` skill, don't restate it.
- **foreman skill rows**: review_ui gains the four flags with one line on when to use them; push gains `--no-try-it "<reason>"`. Keep the always-on description budget (`scripts/check.py` must pass).
- **preview-cleanup.py**: `preview-cleanup.py try-it-<ticket>` works like today's owner match. New `--list-stale`: list `try-it-*` previews whose ticket is closed or whose push request is done (read ticket status with `foreman show <id> --json` from the repo that owns the ticket prefix; read push state with `foreman show <id> --overlay --json` or the board's stage), printing unit, owner, ticket and why. It never removes anything itself.
- **orient** runs `preview-cleanup.py --list-stale` and lists what it finds under a short heading; removal stays a recommendation.
- A newly merged CLI flag needs the installed CLI rebuilt first (today the review_ui flags failed with a usage error until a rebuilt CLI was used). Add one line to close-out: if `ask review_ui --url` prints the usage line, post the CLI install chore.

## Rules
- Write only in this worktree and in /Users/ryanmessner/dev/utils/skills/builds/sk-a1b/. Do not touch the skills main checkout (other sessions have uncommitted work there), ~/.claude, ~/.agents, ~/.pi or any config.
- No commits, pushes, merges. No real board asks. No devserve `up`/`down` against real previews other than ones you start yourself with `FOREMAN_SESSION=try-it-sk-a1b-test` for acceptance check 8, and remove those before the report.
- **Stop processes by PID only.** Never `pkill -f`, `killall` or a pattern kill.

## Browser checks
None: no UI in this ticket. For check 8, use a real foreman worktree preview only if you can do it without touching other worktrees; otherwise prove the cleanup selection with tests on a stubbed `devserve ls --json` and say so.

## Build loop
Use the `foreman` skill's best-effort sender for `foreman progress sk-a1b "<milestone; next step>"` at milestones.
For a build-time question you cannot answer, run `foreman ask decision sk-a1b --question "<question>" --text $'What: …\nPart of: fm-uo5, Try it before push\nFrom: found while building sk-a1b\nWhy now: …' --option "<A>" --option-detail "<A>=<what happens>" --option "<B>" --option-detail "<B>=<what happens>" --recommendation "<A>"` directly, then `foreman wait <id> --timeout 7200` in your shell. Resume only with `state: answered`.

## Done when
- dispatch, foreman, orient (and the brief template) carry the decisions above, each rule in one place.
- `python3 -m unittest discover -s skills/dispatch/scripts` passes, including new tests for `try-it-<ticket>` removal and `--list-stale`.
- `/opt/homebrew/bin/python3 scripts/check.py` passes (the default python3 lacks tomllib).

## Report back
Write /Users/ryanmessner/dev/utils/skills/builds/sk-a1b/report.md: what changed, evidence, review findings per axis (fixed and left open), final gate output. Use the best-effort sender for `foreman report sk-a1b --path <report path>`. Then print TRY-IT-CLOSEOUT DONE alone on the last line.
