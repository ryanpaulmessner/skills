# Brief: sk-kq3

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/self-harness on fix/sk-kq3-self-harness. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-kq3`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-kq3 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-kq3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-kq3/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-kq3/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-kq3 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-kq3/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-kq3 report] ~/dev/utils/skills/builds/sk-kq3/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A build prepared with `launch.py go --self` (its loop has `Author: coordinator`) can be moved through `launch.py` to a briefed build on a new harness or model. It keeps its worktree, branch, Herdr space and worktree guard, and its commits and uncommitted changes are untouched. Six docket builds are stalled on the Antigravity quota right now waiting for this, so keep the change small and land it fast.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-kq3` in the main checkout.
- `skills/dispatch/scripts/launch.py`:
  - `prepare()`, around lines 600 to 700: how `--self` writes the loop (`Author: coordinator`, no Harness, Model or Brief).
  - `prepared()`, around line 885: the `coordinator change: no build brief` refusal.
  - `start()`, `restart` and `resume`.
- `skills/dispatch/recovery.md`; `skills/dispatch/launch.md` (the `--self` path).


## Tickets
sk-kq3. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through the `launch.py` CLI with a fake `hc`. Write these tests first:
- A `--self` loop whose worktree has commits and uncommitted changes is converted to a briefed build on `anthropic/claude-haiku-5-5`, and the build starts:
  - The `hc run` argv carries the model.
  - The cwd is the same worktree, on the same branch.
  - The `herdr.space` label is the build name.
  - The loop now has Harness, Model, Brief and Report, and no `Author: coordinator`.
  - The worktree's commits and diff are unchanged.
- A plain `--self` loop that hasn't been converted still refuses `start` with today's message.
- Converting refuses if a live terminal is already running in the worktree, so stop it first.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 420a3094a7afd342819fc6f2a318923fcd7bf50a: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Pick the smallest interface and say why in the report. The ticket suggests two:
  - `launch.py go <ticket> --from <fills> [--model …]` on a ticket with an existing `--self` loop writes the brief and starts it in place.
  - Or a small `launch.py brief <ticket> --from <fills>` followed by `start`.
- The brief has to tell the build the worktree already holds the coordinator's work in progress, to review it before building on it.
- No other change to `--self` behaviour.


## Scope and boundaries
Allowed: `launch.py` (prepare, prepared and start paths for `--self`), its tests, and one line each in `recovery.md` and `launch.md`.

Off limits: `model_fallback.py`, plus `launch.py` model selection and `restart`'s model choice, which belong to the siblings below.

Siblings running:
- sk-7r1: `fallback` and `restart`'s model choice.
- sk-xr6.3: model source.
- sk-xr6.2: `loop_record.py`.
- sk-y8q: `recheck.py`.

`publish` merges main, so keep your edits away from their functions.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-kq3 devserve up`; otherwise use the launch owner self-harness. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-kq3/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-kq3 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/self-harness. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
