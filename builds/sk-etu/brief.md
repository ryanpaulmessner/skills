# Brief: sk-etu

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-anotherround on fix/sk-etu-another-round. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-etu`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-etu --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-etu question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-etu/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-etu images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-etu/report.md, not inside this worktree. Then run `hc send t75 "[sk-etu report] /home/rpmessner/dev/utils/skills/builds/sk-etu/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A build that was parked with its work committed, and whose terminal has since gone, can start another round in the same worktree and branch through the launcher, with a new brief and report path, instead of stopping at "already attempted".


## Read first
- AGENTS.md; `docket show sk-etu` in the main checkout (the real case: docket-lqi.16 and six more)
- skills/dispatch/scripts/launch.py: `prepare`, `prepared`, `fill`, `start`, `available`, `check_retired`, `check_tree`, `record_design` (added in sk-8me: the pattern for a command that changes an existing loop record under a lock after re-running the live check), the STARTUP table and `confirm`
- skills/dispatch/scripts/closeout.py: how publish and retire read `Report`, `Brief`, `Terminal`, `Base SHA`, `Fix rounds` from loop.md (`rg "fields\[|a\.report|a\.brief" skills/dispatch/scripts/closeout.py`)
- skills/dispatch/scripts/go-state.py: `stale_claims` and stopped builds (a ticket in_progress with no live terminal)
- skills/dispatch/launch.md, closeout.md (the "For each fix round" line and "If its terminal is gone"), recovery.md
- skills/dispatch/scripts/test_launch.py (the harness: fake hc, docket, gh; real git)


## Tickets
sk-etu. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at launch.py's command line with the existing harness and real git worktrees.
- Design the round lifecycle as a small explicit table first (states: prepared, launched, parked with terminal gone, round prepared, round launched; events: round, fill, start), per the house state machine rule; keep it as data beside the existing STARTUP table if it carries more than two transitions.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against dd1403285e7e746f0142e9d4517c3e847152f2fa: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- New command: `launch.py round <ticket>`. Run from the main checkout in the coordinator terminal like the others.
- Allowed only when ALL hold; each refusal names what to inspect: the loop record exists and is a build (not `Author: coordinator`, not a design round); it was launched (has a Terminal line); its worktree exists, is a separate worktree root on the recorded branch, and is clean; no live terminal is labelled `ticket=<id>` for any of the build's tickets, and the recorded terminal address is finished or absent from `hc ls --all`; no brief for the next round exists yet.
- What it does: resolves the next brief and report paths (`docket doc path brief <ticket> --next`, same for report; require the round numbers to agree), writes the brief from the template with the same standing rules and the current coordinator address, a `## This round` slot (what changed since the last round and what to do now) in addition to the usual slots, and the previous report path pre-filled under Read first. Then `fill` and `start` work for that round.
- The loop record: keep Build name, Tickets, Worktree, Branch, the original Base SHA and all history lines; under the lock, update `Brief` and `Report` to the new paths, increment `Fix rounds`, record the old Terminal as `Previous terminal: <address>` and clear the fields that make `start` refuse (`Launch`, `Terminal`), so the existing start path is reused unchanged where possible. `Coordinator` becomes the current terminal.
- `start` for a round: the worktree HEAD will differ from Base SHA (the build committed), so the "worktree HEAD changed since prepare" check compares against the HEAD recorded by `round` (store it as `Round HEAD`), not Base SHA. Design lines: re-run `check_approval` live exactly as a first launch does, from the new brief's `## Design`; the brief's Design must equal the loop's existing Design lines unless the loop says None and the brief names an approved pick (the sk-8me case); never weaker.
- Queue checks at start: a parked ticket is `in_progress` with no terminal, so `docket ready --go` omits it or shows a stopped pickup. Read what docket actually prints for such a ticket (probe with the fake only after reading `docket ready --help`; do not guess the real output: if it is not determinable from help and the go-state code, send a question). Capacity (`docket capacity --json`) must still have a free slot (`remaining` positive or the id in `next`); never bypass a held or needs_design state.
- closeout.py must keep working for a round: publish and retire read the latest Report and Brief; add a test that publish after a round uses the round's report.
- Docs: closeout.md's fix-round line and recovery.md point at the command in one line each; launch.md gets one short paragraph. Do not touch SKILL.md unless a byte count allows and it is needed (cap 9,000 bytes).


## Scope and boundaries
- Allowed: skills/dispatch/scripts/launch.py, closeout.py (only what reading a round needs), their tests, skills/dispatch/brief-template.md (only if the round slot must live there), launch.md, closeout.md, recovery.md.
- Sibling builds now: skills-optionsides (sk-te6) edits closeout.py `check_captures`, to-tickets and test fixtures; skills-runsheet (sk-206) edits go-queue.md. Stay off those parts; merge main before the final report.
- Never touch ~/dev/utils/docket or its worktrees.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-etu devserve up`; otherwise use the launch owner skills-anotherround. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-etu/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, failing first, real git: launched build → terminal finished and removed → `round` → `fill` → `start` launches in the same worktree with the round-2 brief and report; loop keeps Base SHA and shows Fix rounds 1 and Previous terminal. Refused, with the record byte-identical: live terminal for the ticket; recorded terminal still listed as live or stopped-but-present; dirty worktree; missing worktree; wrong branch; design round; coordinator change; never launched; next brief already exists; a pick no longer approved at start.
- `closeout.py publish` after a round reads the round's report (test).
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 -m unittest discover -s scripts`, `python3 scripts/check.py` pass; the suite also passes under Python 3.9 (`uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`).
- The report has a heading "For docket" with the exact commands t1fx runs for docket-lqi.16.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
