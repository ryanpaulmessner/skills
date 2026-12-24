# Brief: sk-z5v

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/coordinator-recheck on fix/sk-z5v-recheck. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-z5v`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-z5v --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-z5v question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-z5v/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-z5v/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-z5v images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-z5v/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-z5v report] ~/dev/utils/skills/builds/sk-z5v/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When something a repo's approved work is waiting on clears, its coordinator is woken once with a line naming what is ready. The triggers are:
- a model's usage-limit mark expires, or is cleared with `reset-limit`;
- a coordinator hold is released or goes stale;
- a question or step it waited on is answered.

Today the coordinator only acts when some other notice happens to wake it, so this approved work sits idle.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-z5v` in the main checkout (and the related sk-h18, sk-nz8 and docket-e65).
- `skills/dispatch/scripts/go-state.py`: the output keys, especially `ready_to_resume` (limit holds whose mark cleared), `stale_holds`, `pending_instructions`, `board`. Also `board_limit_holds()`.
- `skills/dispatch/scripts/model_fallback.py` `limits()` (marks expire at their reset time) and `launch.py hold-limit` (the reason carries `limit:<model>` and an `--until` time).
- The turn-end check `skills/dispatch/scripts/stalled-go.py` (with `test_stalled_go.py`) and how Claude Code and pi house-guard call it at turn end. Find out what it does today and what it can't do. It only runs when a turn ends, and an idle coordinator has no turns.
- `hc --skill`: is there a scheduled or delayed wake? If not, find what can run on a timer on this host: a systemd user timer, a long-lived waiter process, or `hc wait` with a timeout in a small loop the coordinator starts.
- `skills/dispatch/SKILL.md` **Go queue and wake-ups**.


## Tickets
sk-z5v. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through a new script's CLI (for example `skills/dispatch/scripts/recheck.py`) with fakes for `go-state`, `docket` and `hc send`:
- A limit hold whose mark has expired produces exactly one wake line naming the ticket. Nothing is sent while the mark is still in force, and nothing is sent again for a state already announced (keep a small per-repo state file).
- A released or stale hold, or an `unclaimed` Go ticket, produces one line.
- go-state exit 1 (unknown) sends nothing and reports the error.

Use `writing-for-agents` for the SKILL.md row. Live sessions are optional.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d0b02054d3e03d89a9b1585499d1f3efdccac209: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- The wake goes to the repo's coordinator by `hc send` as one line, for example `[dispatch] recheck: ready_to_resume sk-81o; unclaimed sk-x`. That's the same channel docket notices use. Find the coordinator address with `docket coordinator --json`.
- Scheduling:
  - Prefer the earliest known reset time (from the `hold-limit` reason, or `limited.json` reset) plus a slow fallback interval (for example every 15 minutes) over a fast poll.
  - If the best scheduler needs dotfiles (a systemd unit or a hook change), build the script and its tests here. Then send me a question naming the exact dotfiles change, and I'll route it.
- Never launch, claim or release anything from the recheck. It only wakes the coordinator, which then follows **Go queue**.


## Scope and boundaries
Allowed: a new script and its test under `skills/dispatch/scripts`, `go-state.py` (read-only use, or a small helper), `SKILL.md` **Wake-ups** (one row), `go-queue.md`. Off limits: docket source, `~/.claude/hooks/` and dotfiles units (ask), real `builds/*`, live terminals except a scratch one you start (`hc run --bg --label ticket=sk-z5v --label scratch=1`), to receive a test wake. Sibling running: sk-nz8 adds an `[docket] unparked` row and a `gate_stalled` rule to SKILL.md **Wake-ups** and a go-state test. Keep to your own row. sk-0l2 is in `launch.py` fallback.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-z5v devserve up`; otherwise use the launch owner coordinator-recheck. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-z5v/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, and the recheck has run end to end with a scratch terminal receiving one wake line.
- The report says how it is scheduled on this host, or the exact dotfiles change needed and the question you sent.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-z5v --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/coordinator-recheck. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
