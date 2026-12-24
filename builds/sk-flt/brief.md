# Brief: sk-flt

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/harness-question on fix/sk-flt-harness-question. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-flt`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-flt --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-flt question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-flt/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-flt/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-flt images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-flt/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-flt report] ~/dev/utils/skills/builds/sk-flt/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
An open question about which harness or model a build should use holds only the launches it decides. Other approved work keeps starting, and the held tickets come back into the queue when it's answered.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-flt` in the main checkout.
- The incident is on work_mac. Ask its owner chat for the details with `hc send work_mac/t19 "[sk-flt] from skills build <your address>: please send me the harness-question report: which question id, which tickets were held, and how (hold reason/waits-on, or the coordinator's stated reason)"`, and wait up to 20 minutes for the reply in your terminal. If no reply comes, reconstruct from this desktop's records: `docket question ls --json`, `docket hold --list --json`, and today's sk-q-852e391b7cda207d (sk-mav's model question).
- `skills/dispatch/SKILL.md` **Owner asks** and **Go queue**, `go-queue.md` (**Hold**, **Slots**), `models.md` (Billing and fallback: "propose once" in `model_fallback.choose`), `launch.md` refusals.
- `skills/dispatch/scripts/go-state.py` (`hold_state`, `waiting_on_you`) and `model_fallback.py` `choose()` (the `no unlimited fallback; propose once` question).


## Tickets
sk-flt. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
First find which mechanism held the extra launches:
- a coordinator rule in the skill text: fix the wording, test with `writing-for-agents` and live Pi sessions on `anthropic/claude-sonnet-5-5`;
- a script that blocks: fix with `tdd` through its tests;
- both.

Required test (fakes): with an open harness or model question on ticket A, ticket B's launch is not refused or held, and A's hold names the question so it releases when the question is answered.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against d0b02054d3e03d89a9b1585499d1f3efdccac209: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- A model or harness question raised by one build or launch holds only that ticket (`docket hold <ticket> --waits-on <question id>`). Never hold the whole queue. Other tickets launch on the next available model per `launch_model()`.
- If the right fix is in docket (for example the question kind blocking all launches), send me a question naming the docket change. Don't edit docket.


## Scope and boundaries
Allowed: `skills/dispatch/SKILL.md` **Owner asks** / **Go queue** (minimal), `go-queue.md`, `models.md` (one paragraph), `go-state.py`, `model_fallback.py` `choose()`, and their tests. Off limits: docket source, `~/.claude/hooks/`, real `builds/*`, live terminals except your scratch test sessions (`--label ticket=sk-flt --label scratch=1`). Siblings running: sk-z5v (new recheck script, one SKILL.md Wake-ups row), sk-nz8 (SKILL.md Wake-ups rows, go-state test), sk-0l2 (`launch.py` fallback, `models.md` in-place switch paragraph). Keep away from those rows and paragraphs.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-flt devserve up`; otherwise use the launch owner harness-question. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-flt/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The report names the mechanism that held unrelated launches, with evidence. The test above passes. Any wording change shows before/after convergence in live sessions.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-flt --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/harness-question. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
