# Brief: sk-myi

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/myi-wait-time on docs/sk-myi-wait-time. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-myi`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-myi --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-myi question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-myi/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-myi/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-myi images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-myi/report-r2.md, not inside this worktree. Then run `hc send t2j7 "[sk-myi report] ~/dev/utils/skills/builds/sk-myi/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A research note that splits a build's waiting time into coordinator time and owner time, with medians, and proposes cuts as ticket drafts.


## This round
The note is good. Fill its one gap and correct one fact, then re-gate:

1. **Owner question → answer time.** Read it with `docket question ls --json`, run from `~/dev/utils/skills` and again from `~/dev/utils/docket`. It's a read, and it gives `created` and `answered` per question, plus `ticket` and `kind`. Don't read `questions/*.md` directly: the guard refuses that. Join each question to the builds through `ticket`, and give the median and spread for questions asked during the 2026-12-19 cohort. Split owner questions from build-to-coordinator questions if the data allows it, and say if it doesn't. Write your script to a file in your worktree's scratch area and run it with `python3 <file>`. A Python heredoc in Bash is what the guard refused before.
2. **Base-moved republishes.** They aren't in the build records. The coordinator's publish logs record them:
   - Find them with `grep -l "base moved" /tmp/claude-1000/s/131124438247/scratchpad/*publish*.log`. Today that finds sk-hsb (2), sk-sij and sk-xt9.
   - sk-i4k.2 also failed on a moved base, but its log was overwritten by the rerun, so cite the coordinator's account for that one.
   - Count them, and state the source.

   Then add a fifth cut draft: publish rebases or retries on a moved base, instead of failing after its gates.
3. Keep everything else as written.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-myi` in the main checkout.
- `notes/2026-12-19-research-pi-build-baseline.md` (waits on the coordinator or owner: 44% in older builds) and its method section.
- Stage logs in `builds/*/loop.md` (`- Stage log:` JSON lines, factory builds since 2026-12-18), the report and brief timestamps, `gates.json`, and `docket pull show` / question history for Approve and answer times (read only).
- `skills/dispatch/closeout.md` and `launch.md` for what the coordinator does between stages.
- The `research` skill for the note format (`docket doc path note research <slug>`).


## Tickets
sk-myi. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`research`: every number comes with the command that produced it.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 5bf0c99a19b23c7c281c7dd9475afd540cd685a6: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Split waits into:
  - report → review start
  - review → publish
  - publish → PR posted, including republishes after "base moved" (three on 2026-12-19: sk-i4k.2, sk-sij twice)
  - PR → Approve
  - Approve → merge
  - owner question → answer
- Proposals are ticket drafts in the note; the coordinator files them. Don't change scripts.


## Scope and boundaries
Allowed: one new research note under `notes/`.

Off limits:
- Scripts, docs, tickets and docket writes.
- Running siblings: sk-f6d (gate time), sk-xr6.5, sk-xr6.10, sk-i4k.3.
- Keep the owner's name, email and private repo names out.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-myi devserve up`; otherwise use the launch owner myi-wait-time. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-myi/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The note has the question → answer split, or a stated reason why it can't, and the corrected republish fact.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-myi --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/myi-wait-time. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
