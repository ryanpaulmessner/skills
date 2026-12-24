# Brief: sk-oc9

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/oc9-worker-prompt on feat/sk-oc9-worker-prompt. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-sonnet-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-oc9`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-oc9 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-oc9 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-oc9/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-oc9/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-oc9 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-oc9/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-oc9 report] ~/dev/utils/skills/builds/sk-oc9/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A build's first prompt starts with the builder worker file's body (`factory/workers/builder/worker.md`), which holds the fixed builder rules, followed by a task-only brief. No rule appears twice, and none is lost.


## Read first
- `docket show sk-oc9` in the main checkout.
- `factory/workers/builder/worker.md` (front matter is used for the model since sk-xr6.3; the body is unused).
- `skills/dispatch/brief-template.md`: which sections are fixed rules (standing rules, build loop, report format, gate recording, devserve, never-push, terminal rules) and which are task fills (Goal, Read first, Tickets, TDD seams, Decisions, Scope, Browser checks, Design, Done when).
- `skills/dispatch/scripts/launch.py`: how the brief is rendered and how the prompt is passed to pi (`go`, `start`, `round`), and `test_launch.py`'s brief tests.
- `factory/factory.yaml` and `scripts/check.py`'s factory check, in case the worker file has a schema.


## Tickets
sk-oc9. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- Use `tdd` at the prompt seam in `test_launch.py`: the first prompt begins with the worker body, then the brief; a fixed rule from the template appears exactly once; round briefs keep working.
- Use `writing-for-agents` when moving the rules: move them verbatim unless a line only made sense inside the brief.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against ccd618eaed9bc146ba57cb3228c26a53c88e3d17: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Move every fixed rule from the brief template into the worker body; the template keeps only task sections and the per-build values (paths, report path, gate-record command with this build's worktree). If a rule needs a per-build value, keep that line in the brief.
- Model choice from the worker front matter is unchanged.
- Rounds (`launch.py round`) must still produce a prompt that carries the worker rules: either the round prompt names the brief that already carries them or prepends the worker body again. Pick one and test it.
- Don't touch coordinator prompts or other repos' worker files.


## Scope and boundaries
Allowed: `factory/workers/builder/worker.md`, `skills/dispatch/brief-template.md`, `skills/dispatch/scripts/launch.py`, `skills/dispatch/scripts/test_launch.py`, `skills/dispatch/launch.md` if it describes the brief's contents.

Off limits:
- `factory/factory.yaml` stages and edges, model choice, `closeout.py`, other repos.
- Running siblings: sk-4ue (`launch.py` prepare worktree base, `sync-main.py`, `closeout.py`; expect a merge in `launch.py`), sk-98x (`closeout.py` approval, verify-merge-approval), sk-i4k.6 (`evals/code-review/`).


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-oc9 devserve up`; otherwise use the launch owner oc9-worker-prompt. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-oc9/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass, and a rendered brief plus worker body for a sample ticket contains every rule the old template had, once. List any rule you dropped or reworded, with a reason, in the report.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-oc9 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/oc9-worker-prompt. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
