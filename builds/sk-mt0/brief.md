# Brief: sk-mt0

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-needsdesign on feat/sk-mt0-needs-design-pickup. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-mt0 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-mt0 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-mt0/report.md, not inside this worktree. Then run `hc send t75 "[sk-mt0 report] /home/rpmessner/dev/utils/skills/builds/sk-mt0/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The coordinator's board check understands docket's new Go-queue state `needs_design` instead of failing on it, and the dispatch skill says what a coordinator does for each reason, so nothing breaks when docket's design-dispatch slice (docket-2jf) is installed.


## Read first
- AGENTS.md; `docket show sk-mt0` in the main checkout (body and the note with the docket coordinator's answers)
- skills/dispatch/scripts/go-state.py (PICKUPS, `main`, `stopped_builds`, `hold_state`, the docstring that lists the output keys) and test_go_state.py with its fake docket
- skills/dispatch/SKILL.md, the Go queue section (the bullets after "**Go queue (docket).**"), and skills/dispatch/launch.md's Design bullet; skills/to-tickets/SKILL.md step 2 (how a design question is filed)
- The new docket's own words from the test binary (see Decisions): `docket ready --help`, `docket capacity --help`, `docket --skill`


## Tickets
sk-mt0. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at go-state.py's command line with the existing fake docket in test_go_state.py.
- `writing-for-agents` for the skill lines: state the before/after wording; one fresh-session scenario, 5 before / 5 after (see Done when).

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against c265a8f9ad291fc2db89e4852761e2dd05745c65: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Test binary of the docket-2jf build: /tmp/claude-1000/s/154433767668/scratchpad/docket-2jf. Use it ONLY in a scratch repo with a temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME (a directory holding a `docket` symlink to it first on PATH for those commands). Never in a real checkout or with the owner's config.
- Facts from the docket coordinator: only `docket ready --go --json` gains rows with `"pickup":"needs_design"` and `"why"` one of `missing`, `incomplete`, `pending`, `not_approved`. Plain `docket ready` omits such tickets. `capacity.excluded` gains needs_design. `docket stalled --json` is unchanged: an open design question reads as `asked`; a ticket with no proposal reads as `stalled`. Verify each against the binary and say where it differs.
- go-state.py: add `needs_design` to PICKUPS. Output gains a key `needs_design`: a list of `{id, why}` for why in missing, incomplete, not_approved. `pending` is accounted (the open design question is the ask) and appears nowhere. Any other or absent `why` is unknown state: exit 1 with a message, like an unknown pickup. A non-empty `needs_design` list makes the board `work`. A ticket must not be reported twice: if it is in `needs_design`, keep it out of `needs_attention` only where both describe the same fact; say what you decided for a ticket that is both stalled with a stopped build and needs_design.
- Dispatch skill, Go queue: one bullet for `needs_design`. missing or incomplete → run the design pass and file the kind-design question per `to-tickets`; not_approved → read the owner's answer, then re-propose with `--supersedes`; pending → nothing: the question is the ask, add no hold and no step. Every Go id may now also end the turn as needs_design/pending. dispatch SKILL.md is 9,763 of 9,800 bytes: shorten elsewhere in that section to make room; never above the cap.
- launch.py already refuses a design ticket without an approved design; do not change it.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/go-state.py, test_go_state.py; skills/dispatch/SKILL.md (Go queue section only), skills/dispatch/launch.md only if one clause is needed.
- Not allowed: ~/.claude/hooks (dotfiles'), docket, closeout.py, launch.py.
- Sibling build in this repo now: skills-ticketparts (sk-edu) edits skill text about filing tickets, including dispatch SKILL.md line 63 (the Next Go pointer). Do not touch that line; expect a small merge with main before your final report.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-mt0 devserve up`; otherwise use the launch owner skills-needsdesign. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-mt0/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, failing first: a `needs_design`/`pending` row → no error, not listed, board unaffected by it; missing, incomplete and not_approved rows → listed under `needs_design` with their why, board `work`; an unknown why → exit 1; existing tests unchanged.
- Scratch check with the docket-2jf binary: a Go-marked ticket labelled design with no question shows `needs_design` in `ready --go --json`, and go-state.py run with that binary on PATH lists it; state exactly what you could and could not reproduce (an owner Go mark and an owner pick cannot be made by an agent: if the scratch store cannot produce the row without them, say so and show the binary's help text instead; do not pass `--owner` or run `docket go`).
- Fresh sessions: given the dispatch skill and a go-state output listing one ticket under needs_design with why missing and one Go ticket whose design question is pending. Count sessions that start the design pass for the first and add nothing (no hold, no step, no second question) for the second. Target after: 5 of 5.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; dispatch SKILL.md byte count stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
