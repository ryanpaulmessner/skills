# Brief: sk-p8u

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/launch-only on fix/sk-p8u-launch-only. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-p8u`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-p8u --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-p8u question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-p8u/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-p8u images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-p8u/report-r2.md, not inside this worktree. Then run `hc send t2j7 "[sk-p8u report] ~/dev/utils/skills/builds/sk-p8u/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Every build is started, restarted, given a fix round or switched to another harness only through `launch.py`, never a bare `hc run`. Each build keeps its own Herdr space named after the build (`herdr.space=<build name>`, folder = its worktree), nested under the repo in the Herdr sidebar, and never becomes a tab in the coordinator's space.


## This round

Review of 75e635d: one Important finding, one cleanup. Merge origin/main first: `launch.py resume` is now on main (sk-82s, PR 171).

1. **Important — recovery.md "Build started by hand" sends work-in-progress builds to a command that refuses them.** It says to stop a hand-launched spaceless build and relaunch with `launch.py restart`, but `restart` only retries an untouched build (clean worktree at base, no report). A hand-launched build that has done work would be killed mid-turn and then cannot be restarted. Fix the recipe:
   - Untouched at base, no report: stop it, then `launch.py restart <ticket> [--model …]` (as written).
   - Has commits, a dirty tree or a report: do not interrupt a working turn. Once its turn has ended, stop it and run `python3 "$D/launch.py" resume <ticket>`, which reopens the build's own session in its own space and records the terminal (check `launch.py resume --help` on main for exact behaviour and whether it applies to agy builds). If resume cannot apply, raise it to the coordinator's owner instead of relaunching.
   Keep models.md's harness-change paragraph consistent with this (harness changes stay restart-only, for untouched builds; otherwise ask).
   Re-run the same writing-for-agents scenario (baseline is your current text) with `pi --model anthropic/claude-sonnet-5-5`, adding a variant where the hand-launched build has commits; show post-edit convergence.
2. **Cleanup:** the worktree has an untracked `.pi/jev-lens.log` from test sessions; remove it (`/usr/bin/rm`) before gates so publish sees a clean tree.

Re-record gates with the same three commands via `closeout.py gate`, update builds/sk-p8u/report.md and send the path.

## Read first
- `~/dev/utils/skills/CLAUDE.md`, `skills/dispatch/SKILL.md`; `docket show sk-p8u` in the main checkout (its body is the spec; the owner's correction is in Why now).
- `skills/dispatch/scripts/launch.py`: `start` (the `hc run` command with `--label herdr.space=<name>`), `restart`, `prepare_round` and round sending, `switch` (fallback), and the agy path added by sk-mav (merged today, PR 169).
- `skills/dispatch/launch.md`, `recovery.md`, `models.md` (where a relaunch or harness change is described).
- `skills/dispatch/scripts/go-state.py` and `skills/orient/SKILL.md`, only if you add the missing-space check.
- Incident: docket's coordinator relaunched 14 builds in agy with a bare `hc run` and no `herdr.space` label, so they are invisible in Herdr (for example t2n1, docket-xg4.23).


## Tickets
sk-p8u. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the `launch.py` seam through `test_launch.py`: `start`, `restart` (Pi and `agy:`), and a fix round that starts a terminal all pass `--label herdr.space=<build name>`. If you add the check, go-state flags a live `ticket=` build terminal with no `herdr.space` label, through `test_go_state.py`. Use `writing-for-agents` for the skill text.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 80906cdb2ddfadc767c9d33bc2a0f21a68ee7d59: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Own space per build, as `launch.py` does today. No tabs in the coordinator space. This is the owner's correction ("I DO NOT WANT THIS MANY TABS").
- The skill text names `launch.py` (`go`, `restart [--model …]`, `round`, `fallback`) as the only way to start or relaunch a build, including Pi to agy changes (`restart --model agy:<model>`).
- Recovery for a build already started by hand without a space: relaunch it with `launch.py restart`.
- Don't relaunch or relabel any live build; docket's coordinator owns its builds.


## Scope and boundaries
Allowed: `skills/dispatch/` (scripts, tests, `launch.md`, `recovery.md`, `models.md`), `skills/orient/SKILL.md` only for the missing-space check. Off limits: real `builds/*` files, live terminals, docket source, `~/.claude/hooks/`. Sibling: sk-81o (owner-chat steps, skill text in `chat.md`/`tickets`/`to-tickets`/`tight-spec`) may launch alongside; it does not touch `launch.py`.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-p8u devserve up`; otherwise use the launch owner launch-only. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-p8u/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass. The skill text says `launch.py` is the only way to start or relaunch a build, and names own-space placement.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-p8u --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/launch-only. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
