# Brief: sk-4wr.7

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/closeoutrecords on feat/sk-4wr.7-closeout-scripts. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.7`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.7 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.7 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.7/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.7 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.7/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.7 report] ~/dev/utils/skills/builds/sk-4wr.7/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Close-out checks run from scripts and their results are saved against the exact commits they ran on, so a coordinator restart or a moved branch never relies on chat history: gate results bound to base and tip, one scripted fresh check before the pinned merge, and a declared install step after it.


## Read first
- AGENTS.md; `docket show sk-4wr.7` (including its note from the model) and `docket show sk-4wr`
- builds/sk-rep/plan.md section 4
- skills/dispatch/scripts/handoff_model.py: attempt, submission and verification are separate; the approved head is rechecked at submission
- skills/dispatch/scripts/closeout.py: `check_publish`, `merge`, `documents`, `gates` (with the failed-gate log from sk-cj7), `push`, `pull_request`, `approved` (prints the pinned merge command and does not run it), retire's `verify_merged`; the PLANS table; test_closeout.py
- skills/dispatch/closeout.md and the publish/merge lines of skills/dispatch/SKILL.md
- `~/dev/AGENTS.md` Workflow: the merge rule (Approve covers one commit; `gh pr merge <n> --merge --repo <owner/name> --match-head-commit <sha>` run alone; never `--auto`)


## Tickets
sk-4wr.7. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the closeout.py command line with the existing fakes.
- `principles` → state-machine-skeleton: extend the PLANS table; no parallel path.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3cf1a5554677fbb079008be4f261988574206150: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Gate record: after gates pass, publish writes `builds/<ticket>/gates.json` in the main checkout with the base commit, the combined tip, each gate command, exit code and time. It is a record (tracked by records pull requests), small, no output text.
- `closeout.py approved <ticket>` additionally requires that gate record to name the pull request's current head and base tip content: if the head or the merged-in base differs from what was gated, it refuses and says to publish again (which re-gates and needs a fresh Approve). It keeps printing the pinned command and still never runs the merge; print the explicit `--repo <owner/name>` form.
- The merge itself stays a command the coordinator runs alone through the guard. Do not add `--auto`, do not have a script execute the merge.
- Install: a repo may declare one install-and-smoke command in a tracked file the build chooses and documents (for example `.agents/closeout.toml`, read with house_toml). New subcommand `closeout.py install <ticket>`: requires the pull request merged and the main checkout at or past the merge commit, runs the declared command, writes target, commit and result beside the build records, and on failure leaves the ticket open with the full log (reuse the failed-gate log writer). No declaration means "nothing to install", exit 0. It never merges and never retries by itself.
- Running gates "in the background" is the caller's job (the coordinator runs publish as a background command); what this ticket guarantees is that the result is on disk and bound to commits. Do not build a daemon.
- Skills itself declares no install command in this ticket.
- Siblings running now: sk-4wr.2 (coordinator-start, orient), sk-4wr.4 (new ask.py and closeout.py `owner_ask`), sk-4wr.6 (launch.py, brief-template.md). In closeout.py stay out of `owner_ask`.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py, test_closeout.py, skills/dispatch/closeout.md, at most two lines in skills/dispatch/SKILL.md (9,000 byte cap; no description changes).
- Tests use fakes or scratch repos only. Push nothing, merge nothing.
- closeout.py must still start under `python -I`.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.7 devserve up`; otherwise use the launch owner closeoutrecords. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.7/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: publish writes the gate record; `approved` refuses when the head moved after gating and when the base moved, and passes when both match; a failed gate writes no gate record; `install` with no declaration exits 0, with a passing command records commit and result, with a failing command keeps the log and exits non-zero, and refuses before the merge.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, and the same under `uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
