# Brief: sk-vk9

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/vk9-granted-pickup on fix/sk-vk9-granted-pickup. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-vk9`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-vk9 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-vk9 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-vk9/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-vk9/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-vk9 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-vk9/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-vk9 report] ~/dev/utils/skills/builds/sk-vk9/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Dispatch keeps working when docket-nwi.13 ships build slots for every job: go-state.py reads pickup `granted`, `launch.py start` starts a granted new job, and every finishing job (fix round, resume, stuck-round step-up, the real build after a design pick) asks docket for a slot with `docket slot ask <id> <kind>` and runs only on the grant. A `--self` build takes and gives back its slot with `docket slot self` / `docket slot release`.


## Read first
- `docket show sk-vk9` in the main checkout.
- `skills/dispatch/scripts/go-state.py` (`PICKUPS`, line 45, and where pickups map to actions).
- `skills/dispatch/scripts/launch.py`: `start`'s pickup check (the sk-rdz condition with `in_next`), `check_round_pickup` (line 1266).
- `go-queue.md` and `SKILL.md` (pickup list in Go queue step 3).
- docket's spec `~/dev/utils/docket/docs/specs/build-slots.md` (read-only), decisions 19 and 20 and the lifecycle table: finishing jobs join the queue only when the coordinator asks and names the kind; docket refuses the ask unless a build exists; a round sent into a live terminal counts too, so it needs the ask and the grant before `hc send`.
- The notes on `docket show sk-vk9`: nwi.13's JSON shapes for ready --go, capacity, `docket slot ask|self|release --json` ({ticket, job, state: granted|waiting|running|freed, granted, waiting}; refusals exit 2) and stalled.
- `launch.py`: `round`, resume, the stuck-review step-up, `design` (after_pick), `--self`, and how each sends work (`hc send` into a live terminal or a new start).
- docket-nwi.13's shape: ask docket's coordinator (`hc send t2j6 ...` with your question) for a sample `docket ready --go --json` row with pickup `granted` for a new job and for an asked job, if the brief's description isn't enough. Use `docket show docket-nwi.13` in `~/dev/utils/docket` read-only for its spec.


## Tickets
sk-vk9. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd`. Seams:
- go-state.py on a ready fixture with `granted` → no "unknown pickup"; the row reads as slot granted.
- launch.py start: pickup `granted` and in capacity next → starts; `granted` not in next → refused.
- check_round_pickup: `granted` with a live build → allowed; `waiting_for_slot` in next with a live build → allowed; `waiting_for_slot` not in next → refused.
- round: calls `docket slot ask <id> fix_round` first; on state `waiting` it stops with a clear "waiting for a slot; rerun on the grant" and sends nothing; on `granted` it sends the round (into the live terminal or a start). Same shape for resume (`resume`), step-up (`step_up`) and the build after a design pick (`after_pick`). A refused ask (exit 2) stops with docket's message.
- A rerun after the grant doesn't ask twice: an existing `granted` for that job is used.
- `--self`: `docket slot self <id>` before work, `docket slot release <id>` at the end (and on failure).
- Fake docket in tests: stub the `docket slot` calls the way existing tests stub `docket capacity`.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 6aa9fc65d63135f85d0a8c048c03dc34b5738356: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Additive for reads: keep every pickup value accepted today, since nwi.13 isn't merged yet.
- Slot asks: if installed docket has no `slot` verb (pre-nwi.13), round/resume/step-up/after_pick behave as today. Detect it once (for example `docket slot --help` exit status) rather than by version string.
- The ask and grant go through docket only; launch.py keeps no slot state of its own.
- `granted` always also requires the ticket in `docket capacity next`, like sk-rdz's rule.


## Scope and boundaries
Allowed: `go-state.py`, `launch.py` (start's pickup check, `check_round_pickup`, and the slot ask in round, resume, step-up, design after_pick and `--self`), their tests, `go-queue.md`, `launch.md`, `models.md` (step-up line), `SKILL.md` (pickup list line).

Off limits:
- docket.
- Running siblings: sk-oc9 (launch.py prompt rendering), sk-vpo (launch.py design and round), sk-v2t (launch.py fallback and round step-up), sk-uxi (brief template). Expect merges in `round` with sk-vpo and sk-v2t; keep the slot ask as one small helper called at each entry point.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-vk9 devserve up`; otherwise use the launch owner vk9-granted-pickup. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-vk9/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-vk9 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/vk9-granted-pickup. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
