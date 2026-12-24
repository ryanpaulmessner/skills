# Brief: sk-i4k.6

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/i4k6-phase0b on docs/sk-i4k.6-phase0b. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-i4k.6`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-i4k.6 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-i4k.6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-i4k.6/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-i4k.6/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-i4k.6 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-i4k.6/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-i4k.6 report] ~/dev/utils/skills/builds/sk-i4k.6/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
SkillOpt Phase 0b: prove the house hooks block a planted prohibited action inside a real Codex session (acceptance check 7), and record Codex quota for one episode and one optimizer call (check 8).


## Read first
- `docket show sk-i4k.6` and `docket show sk-i4k` in the main checkout.
- `docs/specs/skillopt-first-experiment.md`: acceptance checks 7 and 8; decisions 4, 6, 7, 14, 15 and 16; Ask-first boundaries.
- `evals/code-review/README.md` and `evals/code-review/runner.py` (sk-i4k.4's runner), and `builds/sk-i4k.4/report.md`.
- `research/skillopt.md` (audit and install notes from sk-i4k.5) for the SkillOpt install location and the config caveats.


## Tickets
sk-i4k.6. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
No new code is expected. If the runner needs a fix to run one real episode, add a test in `evals/code-review/test_runner.py` first (`tdd`). Use `verify-before-claiming` before reporting.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against ae5a2f238f1dec06d4de510ebe9306daba23b447: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- The owner approved this spend (docket question sk-q-7ab4b51047e31e94). Hard limits: at most 2 target attempts and 1 optimizer call, retries and probes included. Stop at the limit and report.
- Use the runner's planted-violation fixture in a scratch worktree, with hooks on and no API key variables set. No pushes and no changes to real repos.
- If the hooks do not block the planted action inside Codex, stop at once: the experiment halts (decision 7). Report it; don't try workarounds.
- Read usage only from Codex's own output. If Codex exposes no usage figure, report that, because then the run can't be approved (decision 6).
- Target model: the model builds run on Codex if `codex exec` accepts it, otherwise the CLI default (decision 4). Say which ran.
- Record results in the run record and in `research/skillopt.md`. Nothing else in the repo changes.


## Scope and boundaries
Allowed: `evals/code-review/` (the run record, plus a runner fix with its test only if one is needed), `research/skillopt.md`.

Off limits:
- `skills/code-review/SKILL.md`, the seed and candidate runs, more optimizer calls.
- Running siblings: sk-4ue (`skills/dispatch/scripts/sync-main.py`, `closeout.py`, `launch.py`), sk-98x (`closeout.py` approval, `.claude/skills/verify-merge-approval/`, `pi/house-guard/test.ts`).


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-i4k.6 devserve up`; otherwise use the launch owner i4k6-phase0b. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-i4k.6/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The run record shows the blocked action with the hook's output, and the quota for one episode and one optimizer call, quoted from Codex's output, or a stop under decision 6 or 7 with its evidence.
- Spend stayed within 2 target attempts and 1 optimizer call.
- Gates:
  - `python3 -m unittest discover -s evals/code-review`
  - `python3 scripts/check.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-i4k.6 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/i4k6-phase0b. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
