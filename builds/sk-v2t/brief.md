# Brief: sk-v2t

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/v2t-credit-fallback on feat/sk-v2t-credit-fallback. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-v2t`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-v2t --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-v2t question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-v2t/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-v2t/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-v2t images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-v2t/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-v2t report] ~/dev/utils/skills/builds/sk-v2t/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When Anthropic credits run out, every anthropic/* model counts as limited at once, and builds go on with ChatGPT: gpt-6.2-sol for normal builds, gpt-6.3-astra for complex slices, gpt-6-luna for chores the coordinator picks. A Sol build whose second fix round is for the same problem moves up to Astra.


## Read first
- `docket show sk-v2t` in the main checkout (the owner's words are quoted there).
- `skills/dispatch/scripts/model_fallback.py`: `LIMIT`, `startup_refusal`, how a limit is recorded and how the next entry is chosen.
- `skills/dispatch/scripts/launch.py`: `fallback`, `model show`, `round`, the stuck-review rule (`stuck` / three rounds) and `hold-limit`.
- `factory/factory.yaml` `x-house.models` (fallback, complexSlice, stuck rule) and `skills/dispatch/models.md`.
- `.claude/skills/verify-factory-stage-log/SKILL.md`.


## Tickets
sk-v2t. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`. Seams: a captured Pi screen with Anthropic's credit error → `startup_refusal`/limit evidence is true and all anthropic/* entries are limited; the next choice is gpt-6.2-sol, or gpt-6.3-astra for a complex launch. A Sol build's second round for the same problem → the round switches to Astra.
- Get the real error text: Anthropic API returns `credit balance is too low` (status 400 with type invalid_request_error). Match that phrase. If Pi words it differently, capture what Pi shows by reading its error-rendering source in the installed pi-coding-agent package; don't spend credits to trigger it.
- Run `verify-factory-stage-log` if the step-up logs a factory event.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 6aa9fc65d63135f85d0a8c048c03dc34b5738356: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- A credit error is provider-wide: it limits every model whose provider is the failing one, with no reset time (it lasts until the owner tops up). Other limit kinds stay per model.
- Fallback order after the Anthropic entries: `openai-codex/gpt-6.2-sol`. Complex-slice fallback: `openai-codex/gpt-6.3-astra`. `gpt-6-luna` stays a coordinator choice for chores (models.md), not a fallback entry.
- Leave `gpt-6.1-terra` out.
- Step-up: count rounds per ticket on Sol; on the second fix round that the coordinator marks as the same problem (reuse whatever `round` records for stuck reviews), launch.py moves the build to Astra in place, as the stuck rule does today. Three-round stuck rule stays for other models.
- `models.md`: replace 6.1-sol with 6.2-sol; state the tier rule in one short paragraph with the owner's intent (cheaper first, but not when it costs more rounds).


## Scope and boundaries
Allowed: `model_fallback.py`, `launch.py` (fallback, round step-up, model show), their tests, `factory/factory.yaml` `x-house.models`, `skills/dispatch/models.md`, the stage-log model if the step-up logs a stage event.

Off limits:
- docket, dotfiles, closeout.py merge and approval paths.
- Running siblings: sk-oc9 (launch.py prompt rendering, brief template), sk-vpo (launch.py design and round), sk-uxi (brief template), sk-u5k (docs only). Expect a merge with sk-vpo in `round`.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-v2t devserve up`; otherwise use the launch owner v2t-credit-fallback. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-v2t/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, `launch.py model show` prints the new order, and the docs match.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-v2t --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/v2t-credit-fallback. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
