# Brief: sk-nz8

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/unpark-wake on fix/sk-nz8-unpark-wake. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-nz8`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-nz8 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-nz8 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-nz8/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-nz8/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-nz8 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-nz8/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-nz8 report] ~/dev/utils/skills/builds/sk-nz8/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When Ryan unparks a repo, its coordinator wakes up and checks for stuck work. A build stuck behind the gate lock (docket's new `gate_stalled`) reaches the coordinator through go-state with a clear rule for what to do.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-nz8` in the main checkout. In `~/dev/utils/docket`, `docket show docket-8o4`.
- docket PR 357 (`gh pr view 357 --repo rpmessner/docket` and its diff): the `gate_stalled` needs_attention row (holder pid, command, worktree) and board `work`. It may not be merged yet; read the branch.
- `skills/dispatch/scripts/go-state.py` (~lines 318–340: board path, `needs_attention` passthrough) and `test_go_state.py`.
- How coordinators get docket notices today (`[docket] ready: …`, `[docket pull] Approved`): find the sender. It is in docket or a skills hook; check `docket --help`, `docket coordinator --help`, `skills/dispatch/*.md` and `~/.claude/hooks/`. Then find what `docket unpark --owner` does, and whether it notifies.
- `skills/dispatch/SKILL.md` **Go queue and wake-ups** and `go-queue.md`.


## Tickets
sk-nz8. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through `test_go_state.py`: a `docket stalled` board with a `gate_stalled` needs_attention row (holder fields included) comes out of go-state intact under `needs_attention`, with board `work`. If you add a skills-side unpark hook or script, test it with fakes. Use `writing-for-agents` for the Wake-ups rule. Live wording sessions are optional (`pi --model anthropic/claude-sonnet-5-5` works).

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 4f8724c8b33551a6ec74d45a51ca65ed79dd0a66: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Skills owns the wake glue. If waking on unpark needs docket to emit something new (a notice line or a hook point), don't change docket. Send me a question naming the exact docket change, and I'll file it with docket's coordinator. Build whatever part works with what docket already offers.
- The `gate_stalled` rule:
  - Read the holder's command and worktree.
  - If the holder belongs to this coordinator (its own build's worktree or its own gate), inspect it and stop the hung gate process.
  - Otherwise tell the owning coordinator by `hc send`, or raise it to Ryan.
  - Never kill another repo's process without checking.
  - Note that `closeout.py` gates now time out after 30 minutes (sk-4j8, merged).


## Scope and boundaries
Allowed: `go-state.py` and its tests, `skills/dispatch/SKILL.md` **Wake-ups** (one row or rule), `go-queue.md`, and a new small script or hook under `skills/dispatch/scripts` if the wake needs one. Off limits: docket source, `~/.claude/hooks/` (dotfiles: if a hook there must change, send me a question), real `builds/*`, live terminals. Siblings: sk-0dz and sk-0l2 (`launch.py`, `model_fallback.py`, `models.md`). No overlap is expected.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nz8 devserve up`; otherwise use the launch owner unpark-wake. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nz8/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The go-state test above passes, and the Wake-ups rule is in place. The report says exactly how unpark wakes the coordinator now, or which docket change is needed and the question you sent.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-nz8 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/unpark-wake. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
