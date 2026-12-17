# Brief: sk-e4y

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-py39 on fix/sk-e4y-python-39. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-e4y`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-e4y --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-e4y question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-e4y/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-e4y images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-e4y/report.md, not inside this worktree. Then run `hc send t75 "[sk-e4y report] /home/rpmessner/dev/utils/skills/builds/sk-e4y/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The house scripts work on a machine whose `python3` is 3.9, as the owner's second machine is: the coordinator scripts, the repo gate scripts and their tests run there, and the house minimum Python is written down.


## Read first
- AGENTS.md; `docket show sk-e4y` in the main checkout
- Every Python entry point here: skills/dispatch/scripts/ (closeout.py, go-state.py, launch.py, sync-main.py, coordinator-start, ready-repos.py, preview-cleanup.py and helpers), scripts/ (check.py, link.py, sync.py), skills/*/scripts/*.py (devserve, walkthrough and others), pi/house-guard/check-file.py and live.py
- How sk-gu6 handled the same problem for the guard: `git log -p -S"ALLOW_MISSING" -- pi/house-guard/check-file.py pi/house-guard/test.ts` (a 3.9-compatible resolver and a test that hides the newer API)
- The two TOML files the scripts read: catalog.toml (check.py, sync.py, link.py) and the docket config's `repos` list (closeout.py, go-state.py)


## Tickets
sk-e4y. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- The red is the existing suites under a real Python 3.9: get one with `uv python install 3.9` (allowed; if the download is refused, stop and ask) and run `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` and the same for `scripts/`. Keep the list of failures.
- `tdd` for any new shared reader. `diagnosing-bugs` for each failure group: fix the cause, not the symptom.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against f6dc2bf95a653201d6bb2e8641bc592d312690ef: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- House minimum is Python 3.9. Write it in AGENTS.md (one line in Rules) and make the suites pass under 3.9 and under the current Python.
- TOML: no third-party dependency. Use `tomllib` when it exists; otherwise a small reader in one shared module, limited to the shapes these two files actually use (tables, arrays of tables, strings, booleans, integers, arrays of strings, comments). It must refuse anything it does not fully understand with a clear error naming the line, never guess. Prove agreement: a test that parses the real catalog.toml and a sample docket config with both the small reader and `tomllib` (when present) and compares the results exactly.
- Where the shared module lives: scripts in skills/dispatch/scripts and scripts/ cannot import each other today; decide the smallest arrangement that does not copy the reader twice (say what you chose and why), keeping each skill directory self-contained when linked into ~/.claude/skills (a linked skill must not import from the repo root).
- Other 3.10+ features (match statements, `zip(strict=)`, `X | Y` type unions evaluated at runtime, `Path.is_relative_to` is fine, `str.removeprefix` is fine, `subprocess`/`datetime` additions): find them by running under 3.9, and replace with 3.9 forms without changing behaviour.
- Tests must not need a 3.9 interpreter to pass on a normal machine; add one test that fails if a file under the listed script folders uses `tomllib` directly or a `match` statement (a cheap guard against regressions), and document the 3.9 run command in AGENTS.md.
- Do not change what any script does on a current Python.


## Scope and boundaries
- Allowed: the Python files listed above and their tests; one new shared module per the decision above; AGENTS.md (one or two lines). Not allowed: skill text, pi/house-guard/index.ts, anything outside this repo.
- No sibling builds are running in this repo.
- Never touch the second machine; this build is local.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-e4y devserve up`; otherwise use the launch owner skills-py39. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-e4y/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Under Python 3.9 (state the exact version and how it was run): `python -m unittest discover -s skills/dispatch/scripts`, `python -m unittest discover -s scripts`, `python scripts/check.py`, `python scripts/link.py` (dry run), `python skills/dispatch/scripts/go-state.py` in this repo's main checkout (read-only) all run; list anything that still cannot and why.
- Under the current Python: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 -m unittest discover -s scripts`, `python3 scripts/check.py`, `nice -n 19 node pi/house-guard/test.ts` pass.
- The small reader and `tomllib` agree exactly on the real catalog.toml and on a docket config sample; malformed input is refused with the line number.
- The report lists every 3.10+ construct found and what replaced it.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
