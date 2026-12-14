# Brief: sk-9ro.6 — devserve tmux backend: every real-service test fails with 'tmux window identity changed' on tmux 3.8

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-tmux on fix/sk-9ro.6-tmux-identity. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (the ticket files are not in your worktree yet). Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-9ro.6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-9ro.6/report.md, not inside this worktree. Then run `hc send t75 "[sk-9ro.6 report] /home/rpmessner/dev/utils/skills/builds/sk-9ro.6/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The devserve tmux backend works on this machine (Linux, tmux 3.8): the root cause of the identity failure is named with evidence and fixed, and the whole real-service suite passes, without weakening the check that protects a foreign tmux window and its database.

## Read first
- /home/rpmessner/dev/utils/skills-tmux/AGENTS.md
- `docket show sk-9ro.6` in /home/rpmessner/dev/utils/skills (the full ticket, with acceptance)
- /home/rpmessner/dev/utils/skills/builds/sk-9ro.4/evidence/integration-2026-12-13.log (the failing run: 43 tests, 29 failures, all in test_tmux_integration.TmuxIntegrationTest, all `AssertionError: 1 != 0 : devserve: tmux window identity changed; refusing to touch it or its database`)
- skills/devserve/scripts/devserve, test_tmux_integration.py, test_integration.py, and skills/devserve/SKILL.md
- docs/specs/devserve.md

## Tickets
sk-9ro.6. Start with `docket update sk-9ro.6 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the existing subprocess fixtures in skills/devserve/scripts (a failing test that shows the cause before the fix).
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against c4a3504ad5ee763de9e9b6d0c1444c62c8b74141: Standards then Spec (the ticket above), plus Risk for persistence, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.
- `diagnosing-bugs`: every phase, starting from the single test `test_backend_override_runs_in_scratch_tmux`.

## Decisions already made
- Do not loosen or remove the identity check to get green. If the check itself is wrong, say exactly what it compares, what it should compare, and why the new comparison still refuses a foreign window.
- The systemd backend passes here; leave it alone unless the cause is shared code.
- It is not known whether the tmux suite ever passed on Linux (it was built for macOS in sk-99j). Find out from git history if cheap; do not assume.

## Scope and boundaries
- Allowed: skills/devserve/ in your worktree.
- The suite uses Postgres as user postgres, password postgres, on localhost over TCP: that works on this machine. It creates only databases and units named devserve_test*, and its own tmux socket. Never touch another database, unit or tmux server.
- A sibling build, skills-apps (sk-9ro.5), is editing skills/devserve/SKILL.md (a recipe section) in another worktree at the same time. Avoid SKILL.md edits unless the fix changes documented behaviour; conflicts are resolved at close-out.
- Before and after each real-service run, `devserve ls --json` in the real configuration must show no devserve_test previews left by you.

## Browser checks
None: no user-facing page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
- Root cause written down with evidence: the two values compared, and why they differ on tmux 3.8.
- `DEVSERVE_INTEGRATION=1 python3 -m unittest discover -s skills/devserve/scripts` passes 43 of 43 (or more, with your new tests), twice in a row.
- With the identity check disabled in a scratch copy, the foreign-window and wrong-socket safety tests fail (show the output), proving the check still does its job. Do not commit that scratch change.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py` and `docket check` (in /home/rpmessner/dev/utils/skills) pass.
- No devserve_test units, databases or tmux servers remain.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Then send the report path as specified above.
