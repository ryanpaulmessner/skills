# Brief: sk-k1q

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/agreewithdocket on chore/sk-k1q-agree-with-docket. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-k1q`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-k1q --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-k1q question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-k1q/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-k1q images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-k1q/report.md, not inside this worktree. Then run `hc send t75 "[sk-k1q report] /home/rpmessner/dev/utils/skills/builds/sk-k1q/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The dispatch scripts agree with docket about which holds are stale and which epics are finished, and read build records (loop.md) through one parser. This is the part of sk-k1q that can be done before docket's new queries (epic docket-hp7) are installed; replacing the rules with those queries is a later round.


## Read first
- AGENTS.md; `docket show sk-k1q` in the main checkout (the review findings and the docket ticket ids)
- skills/dispatch/scripts/go-state.py: `hold_state` (staleness) and `finished_epics`
- The three loop.md readers: in launch.py, closeout.py and go-state.py (search for the `- Field: value` regexes; two differ)
- Docket's rules, read only, in ~/dev/utils/docket (do not edit, do not run docket there): docket-core's hold staleness (the grace period applies only to rescope holds) and finished epics (an epic is finished when it has no open descendants, not only no open direct children). Quote the source lines you relied on in the report.
- test_go_state.py, test_launch.py, test_closeout.py


## Tickets
sk-k1q. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at each script's CLI, as the existing tests run them. One failing-first test per drifted case.
- `principles`: do not over-abstract. The shared parser is one small function with one regex; the scripts keep their own field handling.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 5f90882544c9eac81da9d128280d1143827d2831: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Hold staleness: match docket-core exactly; a non-rescope, non-waiting hold gets no grace period if core gives it none. If core's rule is not what the review said, follow the code and say so.
- Finished epics: count open descendants at any depth.
- One loop.md parser: put it where all three scripts can load it the way they already share code (closeout.py loads launch.py and sync-main.py with runpy; go-state.py imports siblings and must still start under `python -I`: see test_isolated_imports.py, and add any new sibling module's importers to its list). Behaviour for well-formed records must not change; where the two regexes disagree today, list each disagreement in the report and pick the stricter reading unless a test depends on the other.
- Out of this round: the design-line check, the pull request body parser, and any call to docket queries that are not installed (`docket --help` shows what is).


## Scope and boundaries
- Allowed: skills/dispatch/scripts/go-state.py, launch.py, closeout.py, a new small sibling module if needed, and their tests.
- Open pull requests 108 (records branch numbering in closeout.py `records_branch`/`check_records`) and 109 (publish Captured check in closeout.py `check_captures`, `check_publish`, `documents`) are not merged; stay out of those functions.
- Never edit anything under ~/dev/utils/docket or ~/.claude/hooks.
- Run tests with `nice -n 19`.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-k1q devserve up`; otherwise use the launch owner agreewithdocket. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-k1q/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Failing-first tests: a non-rescope hold inside the old grace period is reported as docket-core would; an epic with all children closed but an open grandchild is not in `finished_epics`; each script reads a record through the shared parser, with a test for every case where the old regexes disagreed.
- The report lists what remains for the later round, per docket-hp7 child.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` and the same under `nice -n 19 uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
