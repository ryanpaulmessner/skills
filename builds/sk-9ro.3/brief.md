# Brief: we-e1m (We Go Next) carrying sk-9ro.3 (skills) — Two analysis dock tests fail on main

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75 (the skills coordinator, dispatching this We Go Next build at the owner's choice). Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/games/wow-addons/wgn-devserve on fix/we-e1m-analysis-dock-tests. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Tickets: the We Go Next ticket we-e1m lives in /home/rpmessner/dev/games/wow-addons/we_go_next_dev (main checkout; `tickets/` is untracked there, so it is not in your worktree). Use only offline `foreman` ticket verbs, run in /home/rpmessner/dev/games/wow-addons/we_go_next_dev: `foreman show we-e1m`, `foreman update we-e1m --status in_progress`, `foreman note`. Never `bd`, never foreman service verbs, never Gas City (`gc`) commands, whatever older text in that repo's AGENTS.md says. Do not touch any other file in /home/rpmessner/dev/games/wow-addons/we_go_next_dev: it has the owner's uncommitted work.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a guard refuses a command, do not route around it in any form; report the exact command and refusal.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-9ro.3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-9ro.3/report.md, not inside this worktree. Then run `hc send t75 "[sk-9ro.3 report] /home/rpmessner/dev/utils/skills/builds/sk-9ro.3/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The two failing analysis tests pass because the real cause is fixed, in the page or in the tests, whichever is wrong, and the fix is seen working in a browser on a devserve preview of this worktree.

## Read first
- /home/rpmessner/dev/games/wow-addons/wgn-devserve/AGENTS.md (medallion and layer boundaries; ignore its beads/Gas City tracking section, which is out of date) and /home/rpmessner/dev/games/wow-addons/wgn-devserve/we_go_next/AGENTS.md or CLAUDE.md if present; ~/dev/games/wow-addons/AGENTS.md
- `foreman show we-e1m` in /home/rpmessner/dev/games/wow-addons/we_go_next_dev
- we_go_next/test/we_go_next_web/live/analysis_entry_test.exs (around line 93) and analysis_test.exs (around line 51); the LiveView and components that render `#analysis-dock`, `#close-analysis-dock` and `#follow-up-context`
- `git log --oneline -15 -- we_go_next/lib/we_go_next_web` to see what changed near the dock recently: if these tests passed before a recent change, inspect that change first
- The `devserve` skill (~/.agents/skills/devserve/SKILL.md)

## Tickets
we-e1m (We Go Next). Start with `foreman update we-e1m --status in_progress` in /home/rpmessner/dev/games/wow-addons/we_go_next_dev. sk-9ro.3 is the skills ticket this build proves; do not edit it.
The coordinator creates new tickets and closes them after verification. Report discovered work rather than creating tickets.

## Skills
- `diagnosing-bugs`: reproduce first, in the browser on the preview, as a user would (open an encounter, open the analysis dock, close it; dismiss a follow-up context). Name the cause before changing anything.
- `tdd`: the two existing tests are the red tests; add one only if the cause is not covered by them.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3c15d33b3eee0a3b11930283ee892a94278bb300: Standards then Spec. Run axes in this session. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- If the page is right and the tests are stale, fix the tests and say which commit changed the behaviour on purpose. If you cannot tell which is intended, send a question with what the browser does and what each test expects.
- Tests need their own database in this worktree: run every mix test command with `MIX_TEST_PARTITION=_dockfix` (the config appends it to the database name). Never run tests against the plain `we_go_next_test` database.
- Elixir house rules: zero compile warnings, no `Process.sleep` in tests, `mix format`. The gate alias here is `mix quality` (read mix.exs for what it runs).
- The app needs `MISE_ZIG_VERSION=0.15.2` in the environment for builds (devserve's config already sets it for previews).
- Do not click Ask in the Analysis page of any preview: it calls a paid model. Built-in questions that need no model are fine.

## Scope and boundaries
- Allowed: files under we_go_next/lib/we_go_next_web and we_go_next/test that the fix needs. No refactors, no formatting of untouched files.
- Off-limits: /home/rpmessner/dev/games/wow-addons/we_go_next_dev (except foreman ticket verbs), ~/.config, ~/dev/dotfiles, the skills repo.

## Browser checks
We Go Next is registered with devserve. From /home/rpmessner/dev/games/wow-addons/wgn-devserve/we_go_next run `DEVSERVE_OWNER=try-it-sk-9ro.3 devserve up`. Confirm `devserve ls --json` shows this worktree and that owner; record unit, URL and database. The preview database starts empty: seed what the dock needs with the app's own fixtures or seed task, using the preview's DATABASE_URL (report the exact commands). Take before and after screenshots of the dock closing (and of the follow-up context if it changes) into /home/rpmessner/dev/utils/skills/builds/sk-9ro.3/evidence/. Report startup or ownership failure rather than improvising a server on another port. Leave the preview running for coordinator close-out.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Done when
- Cause named with browser evidence.
- `MIX_TEST_PARTITION=_dockfix mix test test/we_go_next_web/live/analysis_entry_test.exs test/we_go_next_web/live/analysis_test.exs` passes; the full `MIX_TEST_PARTITION=_dockfix mix test` (use `--exclude` only for tags the repo already excludes by default) has no failure that is not also on 3c15d33b3eee0a3b11930283ee892a94278bb300; `mix quality` result reported.
- Preview running under owner try-it-sk-9ro.3 with screenshots saved.

## Report back
At the standing-rules report path: what changed, cause, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Include a `## Try it` block: preview unit, owner and URL; the seed commands with the preview database settings; the exact clicks and what the owner should see. Then send the report path as specified above.
