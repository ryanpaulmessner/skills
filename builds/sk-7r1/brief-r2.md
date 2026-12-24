# Brief: sk-7r1

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/agy-limit-detect on fix/sk-7r1-agy-limit-detect. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-sonnet-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-7r1`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-7r1 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-7r1 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-7r1/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-7r1/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-7r1 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-7r1/report-r2.md, not inside this worktree. Then run `hc send t2j7 "[sk-7r1 report] ~/dev/utils/skills/builds/sk-7r1/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A usage limit on an Antigravity build gets recognised and marked with its reset time. A restart without `--model` never relaunches on a model marked limited.


## This round

The review found one Important issue. Everything else is accepted: the native-message path, the reset-time parsing, and `restart_model()`.

1. **Important: the screen path misses the real Antigravity screen.** The coordinator saved the real t2v1 screen from 2026-12-18 at `~/dev/utils/skills/builds/sk-7r1/agy-quota-screen.txt`. Run your 23e423d `model_fallback` against it:
   - `agy_quota_menu(view)` is True.
   - `refusal()` raises `no current provider limit error` on the body above the editor, and on the whole screen without the footer.

   The cause is what follows the `⚠ You've reached your Google AI Ultra quota limit. Resets 3:32 PM.` line:
   - `Upgrade your plan:`
   - the `https://antigravity.google/g1-upgrade?…` URL
   - `Error ID: …`

   So the refusal line is never one of the last two lines `refusal()` looks at. The menu below the editor also has description lines (`Higher rate limits and faster quota refreshes`, `Purchase top-up credits in your browser`, `Continue with another available model (/model)`), and its own `Quota limit reached  (Google AI Ultra)` header.
   - Fix: strip those trailing lines, the same way the existing option and hint stripping works. Keep the quote and example guards.
   - Test it with the file's contents verbatim as a fixture, through `switch` (with the native message absent) and through `startup_refusal`. Both should mark `agy:gemini-4-carbon-medium` with `until` at the next 3:32 PM.
2. **Cleanup:** the coordinator removed the untracked `.pi/` folder. Don't commit one.

Re-record the same three gates with `closeout.py gate`, add a short Round 2 section to the report and send the path.

## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-7r1` in the main checkout, including its note about `restart`.
- `skills/dispatch/models.md`.
- `skills/dispatch/scripts/launch.py`: `fallback` (its antigravity branch, around line 1455) and `restart` (how it chooses the model).
- `skills/dispatch/scripts/model_fallback.py`: `LIMIT`, `AGY_QUOTA`, `AGY_QUOTA_OPTION`, `refusal`, `update`, and how `until` is set.
- The captured screen and native message are in the ticket body. Use them verbatim as test fixtures.


## Tickets
sk-7r1. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through the CLI with a fake `hc`. Write these tests first:
- **Native message only:** `fallback` on an agy build whose `hc get` status is `{"state":"error","msg":"Individual quota reached. … Resets in 1h54m0s."}` marks `agy:<model>` with `until` about 1h54m ahead.
- **New screen only:** the `⚠ You've reached your Google AI Ultra quota limit. Resets 3:32 PM.` line, followed by the quota menu, marks it with `until` at the next 3:32 PM local time.
- **Restart:**
  - With the recorded model limited and no `--model`, `restart` launches on the host default, or on the first unlimited fallback if the default is limited too, and prints which it chose.
  - With the recorded model unlimited, `restart` behaves as it does today.
- Quoted or example text still isn't taken as limit evidence: keep the existing guards.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 64ec97aa4b06b3e391d9f0d2790046447806960e: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- The running agy build stays in place. Only the mark and the next launch change.
- `--model` on `restart` still wins.


## Scope and boundaries
Allowed: `launch.py` (fallback's antigravity branch, and restart's model choice), `model_fallback.py`, their tests, and one sentence in `models.md` about restart. Off limits: the Pi fallback path, `closeout.py`, `recheck.py`.

Siblings running:
- sk-y8q: `recheck.py`.
- sk-8uy: skill text.
- sk-xr6.1: `factory/`.

None of them touch these files.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-7r1 devserve up`; otherwise use the launch owner agy-limit-detect. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-7r1/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-7r1 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/agy-limit-detect. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
