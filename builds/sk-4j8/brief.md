# Brief: sk-4j8

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/gate-timeout on fix/sk-4j8-gate-timeout. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4j8`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4j8 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-4j8 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-4j8/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-4j8/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-4j8 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4j8/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-4j8 report] ~/dev/utils/skills/builds/sk-4j8/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A gate that hangs can no longer stall builds for hours. `closeout.py` runs each gate command with a time limit, and when the limit expires it kills the gate and everything the gate started, then fails with a log that says it timed out. Briefs that take a shared lock put the time limit inside the lock, so the lock is released.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-4j8` in the main checkout.
- `skills/dispatch/scripts/closeout.py`: `run_gates()` (~line 736; runs `sh -ec <command>` through `run()` with no timeout), `gate_log()`, `GateFailure`, the `gate` and `publish` argument parsers, and `run()`/`output()` near the top.
- `skills/dispatch/scripts/test_closeout.py`: the existing gate tests (search `gate`).
- `skills/dispatch/launch.md` (brief **Done when**), `skills/dispatch/SKILL.md` **Small changes**, and `skills/dispatch/brief-template.md` if it names gate commands.
- Context: docket's coordinator wraps gates as `flock <scratchpad>/gate.lock nice -n 19 env … cargo test …`. One hung `cargo test -p docket-window` held that lock for 11 hours on 2026-12-18 (see `~/dev/utils/docket/builds/docket-xg4.23/gates.json` for the shape).


## Tickets
sk-4j8. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through `test_closeout.py`'s CLI seam:
- A gate that runs `sleep` past a short limit fails `closeout.py gate` within the limit. Its process group is gone, including a child it spawned (for example `sh -c 'sleep 60 & wait'`). The gate log names the timeout and the limit.
- A normal gate still passes and is recorded as before.
- The override flag sets the limit for both `gate` and `publish`.

Use `writing-for-agents` for the `launch.md` text. Live wording sessions are optional: Pi Neon and Codex are limited on this host, but `pi --model anthropic/claude-sonnet-5-5` works if you choose to run them.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 90d82c61a0fff528d4dd50212cc240f79a5869f4: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Default limit: 30 minutes per gate command, with a `--gate-timeout <seconds>` override on `gate` and `publish`. Keep the recorded gate list format (gates.json) unchanged, so it stays compatible with existing records.
- Kill the whole process group. Start each gate in a new session (`start_new_session=True`) and on timeout send SIGTERM to the group, then SIGKILL after a short grace period. Python 3.9+ only, with no new dependencies.
- Doc: in briefs, a gate that takes a shared lock wraps the command as `flock <lock> timeout <limit> <command>`, so the limit runs inside the lock. Waiters may add `flock -w <seconds>`. Put this as one rule in `launch.md` near **Done when** (or in `SKILL.md` **Small changes** if gate commands are described there).


## Scope and boundaries
Allowed: `skills/dispatch/scripts/closeout.py`, `test_closeout.py`, `skills/dispatch/launch.md` (one rule), and `SKILL.md` **Small changes** only if needed. Off limits: docket's repo and its briefs, `~/.claude/hooks/`, real `builds/*`, live terminals. Sibling: sk-p8u is in review (PR 175: `launch.md`, `recovery.md`, `models.md`, `orient`), so keep `launch.md` to one added rule to limit conflicts.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4j8 devserve up`; otherwise use the launch owner gate-timeout. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4j8/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass. A scratch run of `closeout.py gate` with a `sleep 120` gate and `--gate-timeout 2` fails in about 2 seconds and leaves no sleep process behind.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-4j8 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/gate-timeout. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
