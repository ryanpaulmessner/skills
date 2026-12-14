# Brief: sk-t9u.1

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-syncmain on feat/sk-t9u.1-sync-main. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question new`, `docket hold`, `docket release` or `docket go` on this repo: use a scratch docket repo for any probe.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop any test session of yours with `hc kill`, one plain command per line, and list addresses in the report.
- If a guard refuses a command, do not route around it in any form; report the exact command and refusal.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-t9u.1 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-t9u.1/report.md, not inside this worktree. Then run `hc send t75 "[sk-t9u.1 report] /home/rpmessner/dev/utils/skills/builds/sk-t9u.1/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
After a pull request merges, one command brings a coordinator's main checkout level with the remote without losing any record the coordinator wrote locally and without leaving the checkout half-synced.

## Read first
- AGENTS.md; `docket show sk-t9u.1` in /home/rpmessner/dev/utils/skills
- skills/dispatch/SKILL.md Close out steps 6 to 9; skills/dispatch/scripts/ (style of existing scripts and tests)
- What the coordinator typed by hand today (the shape to replace): for each changed or untracked file under tickets/, questions/, builds/: if identical to origin/main's copy, drop the local one; otherwise save it aside; then `git merge --ff-only origin/main`; then copy the saved files back. `git pull` is not usable there (rebase setting; an unowned modified .claude/settings.json must be left exactly as it is).

## Tickets
sk-t9u.1. Start with `docket update sk-t9u.1 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: tests first, at the script's command-line seam, with real git in temporary repos and fake `hc`/`docket`/`gh` on PATH, as skills/dispatch/scripts/test_coordinator_start.py and test_go_state.py do.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 9a33fcf3f44a0cd567e3c0d84ff65de962808dd4: Standards, Spec, and Risk (a script that deletes or moves files in the main checkout must fail safe). Run axes in this session. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for the skill text: say the command, not the steps it replaces.

## Decisions already made
- skills/dispatch/scripts/sync-main.py [repo-path], Python standard library only. Steps: refuse unless on the default branch of the main checkout with no merge in progress; `git fetch origin <default>`; plan; apply; verify HEAD equals origin's; print one line per kept, dropped or restored file and a final state line. `--dry-run` prints the plan and changes nothing.
- It manages only paths under tickets/, questions/ and builds/ (not builds/*/evidence/). Any other modified or untracked path that would block the fast-forward makes it refuse with the path named; other local changes that do not block (such as .claude/settings.json) are left untouched.
- A local file that differs from the merged copy wins and is restored after the fast-forward (the coordinator's newer answer or note). A local file the merge deletes or renames: refuse and name it.
- Saved files go in a temporary folder outside the repo; if any step after the save fails, the script restores the pre-run state and exits non-zero. Never `git stash`, never `git reset --hard`, never `git clean`.
- Exit codes: 0 synced or already level; 2 refused (nothing changed); 1 failed and restored.
- The records-publication rule (how these local records reach main) is the owner's choice and NOT part of this build: put three short options with a recommendation in the report for the coordinator to ask him.
- dispatch Close out: replace nothing wholesale; add the command where the main checkout is updated after a merge (one sentence).

## Scope and boundaries
- Allowed: skills/dispatch/scripts/sync-main.py and its test, skills/dispatch/SKILL.md (one sentence).
- Never run the script against /home/rpmessner/dev/utils/skills or any real checkout: temporary repos only. Sibling builds running now, all touching skills/dispatch/: skills-syncmain (sk-t9u.1: scripts/sync-main.py, Close out text), skills-launch (sk-t9u.2: scripts/launch.py, Prepare/Launch text), skills-emptyboard (sk-t9u.5: scripts/go-state.py, Go queue text). Keep your SKILL.md edits to the sentences your ticket names; the coordinator resolves overlap at close-out.

## Done when
- Tests cover: identical untracked file blocks the merge (dropped, then synced); newer local question answer survives; already level; unmanaged blocking path refuses with nothing changed; failure mid-way restores; dry run changes nothing. Each seen failing first.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in /home/rpmessner/dev/utils/skills pass.

## Browser checks
None.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Include a `## Try it` block with the exact command the owner can run and what he should see. Then send the report path as specified above.
