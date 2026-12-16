# Brief: sk-k1q

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/docketqueries on chore/sk-k1q-docket-queries. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-k1q`, at most five at a time. No other child sessions.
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
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-k1q/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-k1q report] /home/rpmessner/dev/utils/skills/builds/sk-k1q/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The dispatch scripts stop re-deriving docket's record rules and ask docket: the board check comes from `docket stalled --json`, build records from `docket doc show loop <ticket> --json`, the design line check from `docket pull verify-design`, and checkout and guard paths from docket. Against an older docket without these, every script behaves as it does today.


## Read first
- AGENTS.md; `docket show sk-k1q` in the main checkout (round 1 summary, what remains per docket child, and the installed commands and contract paths in the last note)
- The contracts, read only, in ~/dev/utils/docket-split (the worktree on docket's integration branch; never edit, never run docket there): docs/specs/docket.md decision 39, docs/specs/design-verification.md, docs/loop-json.md, docs/guard-facts.md, and the key mappings in builds/docket-hp7.1/report.md and builds/docket-hp7.2/report.md. If a path is not there, ask the coordinator; do not guess a shape.
- skills/dispatch/scripts/go-state.py, launch.py, closeout.py, loop_record.py, sync-main.py (`branches()` shows the house pattern for "new docket command, old docket fallback")
- builds/sk-k1q/report.md (round 1)


## Tickets
sk-k1q. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at each script's CLI with the fake docket the tests already use; add the new commands to the fake. Failing first per switch-over. One commit per docket child (hp7.1, hp7.3, hp7.2 verify-design, hp7.4), each green.
- `principles`: port logic, leave cruft. When docket answers a question, delete the Python rule that answered it; keep a fallback only as long as the old-docket path needs it, clearly marked.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e337c7ae2c4b463058fd0de240d56720af58ec19: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- hp7.1: go-state.py's output keys and exit codes do not change (the Stop hook and the coordinator read them). Where `docket stalled --json` now carries board, stale_holds, finished_epics, go_outside_queue, needs_design, needs_attention, skipped, unreported, take docket's values; report any key whose meaning differs from go-state's instead of papering over it. `closeout.py retire`'s 'epic finished' notice uses the same finished-epics answer (today it looks at direct children only).
- hp7.3: `loop_record` becomes the one place that reads a record: docket's JSON when the command exists, the regex otherwise. Writers of loop.md are unchanged.
- hp7.2: launch's design-line approval check uses `docket pull verify-design "TICKET QUESTION PROPOSAL OPTION" --json` (exit 0 complete; exit 1 with gaps [{subject,item,reason}]; other nonzero is an error, never "complete"). Print the gaps in the refusal.
- NOT this round: `docket pull check-body` and anything in closeout.py's publish body checks (`check_captures`, `check_publish`, `documents`, the body parser). That is ticket sk-kle, not yet approved.
- hp7.4: use `docket pull checkout URL --json` and `docket guard paths --json` where a script infers a checkout or a guarded path today; if no script does, say so and change nothing.
- Old docket detection: as `branches()` does (exit 2 with stderr starting `error: unknown command`), or a missing key in the JSON. Any other failure refuses; never fall back silently on an error.
- go-state.py and closeout.py must still start under `python -I` (test_isolated_imports.py).


## Scope and boundaries
- Allowed: skills/dispatch/scripts/*.py and their tests; one line each in skills/dispatch/go-queue.md or closeout.md only if an instruction changes.
- Never edit ~/dev/utils/docket*, ~/.claude/hooks, or the owner's config. Probe real docket output only read-only in this repo's main checkout (`docket stalled --json`, `docket doc show loop sk-k1q --json`) or in a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME.
- Run tests with `nice -n 19`.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-k1q devserve up`; otherwise use the launch owner docketqueries. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-k1q/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- For each switch-over: a test with the new command present and one with it absent (old docket), both passing; the drifted cases from round 1 still pass through docket's answer.
- In the main checkout, read only: `python3 <worktree>/skills/dispatch/scripts/go-state.py` output compared with main's go-state.py output on the same board; differences listed and explained.
- The report lists Python rules deleted, fallbacks kept, and anything docket does not yet answer.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` and the same under `nice -n 19 uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
