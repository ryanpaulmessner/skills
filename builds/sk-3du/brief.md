# Brief: sk-3du

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/3du-home-path on chore/sk-3du-home-path. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-3du`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-3du --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-3du question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-3du/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-3du/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-3du images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-3du/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-3du report] ~/dev/utils/skills/builds/sk-3du/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
No tracked file under `builds/`, `tickets/`, `docs/`, `notes/` or `research/` in this public repo contains the owner's home path, and `scripts/check.py` fails if one ever does again.


## Read first
- `docket show sk-3du` in the main checkout.
- `scripts/check.py` and `scripts/test_check.py` (how checks report errors; how tests fake `HOME`, from sk-wd5).
- `skills/dispatch/closeout.md` and `closeout.py`'s publish and records rewrite of the home prefix to `~`, so the gate and the rewrite agree.


## Tickets
sk-3du. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` for the gate: a planted file under a scanned folder containing the fake `HOME` makes check.py report an error naming the file; `~/...` does not.
- `verify-before-claiming`: paste `git grep -c "$HOME" -- builds tickets docs notes research | wc -l` before (about 222) and after (0).

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against c8feca1a7d808629949a6a9a408d85054d4c730b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Rewrite: replace the literal `$HOME` prefix with `~` in tracked files under those folders, in one commit of its own (`chore(sk-3du): rewrite home path to ~ in tracked records`). No other content changes. Compute the path at run time; never write it into code, tests or docs.
- Gate: check.py reads tracked files from `git ls-files` under those folders and reports `home path in <file>` as an error. Use `Path.home()` at run time; skip when it is `/` or empty.
- Add two lines to `skills/dispatch/closeout.md` saying other repos can run the same one-time rewrite and add a similar check.
- Git history is not rewritten.


## Scope and boundaries
Allowed: tracked files under `builds/`, `tickets/`, `docs/`, `notes/`, `research/` (prefix rewrite only), `scripts/check.py`, `scripts/test_check.py`, `skills/dispatch/closeout.md`.

Off limits:
- Untracked files, other repos, git history.
- Running siblings: sk-oc9, sk-ujc, sk-uxi, sk-vpo (`skills/dispatch/scripts`, brief template), sk-wd5 is merged. Their builds will write new `builds/<id>/` records; publish already rewrites those.
- Ticket records the owner writes (docket owner fields): the rewrite touches only path text in bodies and notes. If the docket guard refuses a ticket file, stop and report it rather than working around the guard.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-3du devserve up`; otherwise use the launch owner 3du-home-path. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-3du/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The count above is 0, the new test passes, and check.py passes on the tree.
- Gates:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-3du --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/3du-home-path. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
