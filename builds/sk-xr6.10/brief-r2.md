# Brief: sk-xr6.10

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/xr610-log-failure on fix/sk-xr6.10-log-failure. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-xr6.10`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-xr6.10 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-xr6.10 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-xr6.10/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-xr6.10/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-xr6.10 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-xr6.10/report-r2.md, not inside this worktree. Then run `hc send t2j7 "[sk-xr6.10 report] ~/dev/utils/skills/builds/sk-xr6.10/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
One failed stage-log write loses only that entry. Later procedures still log, and the printed recovery covers every stage that was skipped. The next prepare never logs an off-graph step because of an earlier failed write.


## This round
The design is right. Three things before publish:

1. **Merge `main`.** Your branch predates PR 205 (sk-xr6.8: check.py exits 0 when only known findings remain) and PR 207 (sk-xr6.9: the fix round at publish logs `review → correct`, and Finding B is GONE). Expect conflicts in:
   - `known-findings.txt`
   - `FactoryStageLog.tla`, the Round guard
   - `FACTORY_STEPS`
   - `mutants.py`

   Keep both sides. After the merge, `check.py` must exit 0 with `check: only the known findings`, and with no B lines left. `mutants.py` must exit 0.
2. **Killed processes:** print a warning at the moment a write fails, as well as the exit report.
   - The immediate warning names the stage and says the process will retry it. It prints no commands, so a stage that the retry logs can't be logged twice.
   - The exit report stays as it is: commands only for stages still unlogged.
   - If the process is killed, the warning still tells the coordinator which stage to check. Add a test for the warning.
3. **Docs:** you may now edit these two files.
   - `skills/dispatch/SKILL.md`: "run the commands it prints, in order, before the next procedure".
   - `.claude/skills/verify-factory-stage-log/SKILL.md`: mark Finding C fixed, describe the retry and the exit report, and update the Scope "Assumed" line.

Then re-gate and report.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-xr6.10` (and its note about one more OneFault line from sk-xr6.9) in the main checkout.
- `.claude/skills/verify-factory-stage-log/SKILL.md` (Finding C, the OneFault config) and `known-findings.txt`.
- `skills/dispatch/scripts/launch.py`: `factory_step`, `_log_failed`, `logged_stage`, `FACTORY_STEPS`. `skills/dispatch/scripts/loop_record.py`: `record_stage`, `current_stage`, the `stage` CLI.


## Tickets
sk-xr6.10. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` with the fake docket and a `record_stage` that fails once. Write these first:
- A procedure whose second write fails still prints a recovery for every remaining stage, and the next procedure logs on-graph from the actual last logged stage.
- A later `prepare` after a failed write logs no off-graph step.
Then run the verify skill. The OneFault lines should report GONE. Remove exactly those from `known-findings.txt`.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 6ca64ede2e610894e2cc1b27917a33da7d38e6e6: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Phase 1's rule stands: logging never refuses a procedure.
- Pick one, and say why: (a) `factory_step` computes the steps from the *logged* stage and walks the graph to the procedure's target, so a missed write is caught up on the next procedure; or (b) print one command per skipped stage. (a) is preferred if it stays on-graph.


## Scope and boundaries
Allowed: `factory_step`, `_log_failed`, `logged_stage` in `launch.py`; `loop_record.py` only if needed; tests; `known-findings.txt`; `FactoryStageLog.tla` only if the hand-written procedure effects must change (say which conjunct and why).

Off limits (running siblings; keep clear so `publish` can merge each):
- sk-xr6.8 (t2xh) adds `integrate` rows and an edge, and is changing `check.py` so known-only exits 0.
- sk-xr6.9 (t2xk) adds a `('round', 'publish')` row and a `publish` → `review` edge.
- Don't add FACTORY_STEPS rows or graph edges.
- Leave `prepare_round` and the round branch of `main()` alone (sk-sij).


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-xr6.10 devserve up`; otherwise use the launch owner xr610-log-failure. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-xr6.10/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Gates:
  - `python3 .claude/skills/verify-factory-stage-log/check.py` (exit 0)
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.10 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr610-log-failure. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
