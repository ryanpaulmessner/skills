# Brief: sk-nda.4 — Merge approval comes from the Pull requests screen, not a filed question

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-mergewait on docs/sk-nda.4-merge-approval-wait. One writer per worktree. Start no child agents except the fresh test sessions this brief authorizes under Skills.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator, except test sessions you started: kill and remove those yourself. Send only to your coordinator or your own authorized children.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.4 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.4/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.4 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.4/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator that has just opened a pull request waits for the owner's approval instead of filing a docket question for the merge, and checks the recorded answer before merging. The steps the owner should try are in the pull request body, where he approves.

## Read first
- AGENTS.md; `docket show sk-nda.4` in /home/rpmessner/dev/utils/skills (the incident and the acceptance lines)
- skills/dispatch/SKILL.md: Close out steps 5 and 6, the Wake-ups table, "Observe and steer" (the line about raising needs-coordinator with `docket question new` is about build questions and stays)
- skills/tickets/SKILL.md Boundaries (line ~78); skills/flow/SKILL.md; skills/finishing-a-development-branch/SKILL.md; skills/pr/SKILL.md
- `docket --skill` and `docket question --help` for what docket itself says about pull-request approval (the docket coordinator is fixing docket's own help text; do not edit docket)
- skills/writing-for-agents/SKILL.md and its references/testing-skills.md

## Tickets
sk-nda.4. Start with `docket update sk-nda.4 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`: this is behaviour-shaping text. Baseline first: with the current dispatch text and a scenario in which the coordinator has just opened a pull request in a docket repo with the merge-approval rule on, run 5 fresh sessions and record how many file (or say they would file) a `docket question new` for the merge. Then 5 with your new text: all 5 must stop and wait. Fresh sessions are authorized for this only: pi on `openai-codex/gpt-6.3-astra`, started with `hc run --bg`, no tools that write (the scenario asks what the session does next, as commands; nothing is executed), each killed and removed by you afterwards. Give each the skill text under test by absolute path in a scratch folder, not this worktree.
- `tdd`: none; text only. skills/dispatch/scripts tests must still pass.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3dac053f81160f41d9ec650c77bad5e57d7fb800: Standards then Spec, in this session. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The owner approves on docket's Pull requests screen; its Approve button records the answer and satisfies the merge-approval hook. Coordinators never run `docket question new --pull` (or any question) to ask for a merge.
- Step 6 becomes: open the pull request, tell the owner in one line with the link, stop. The approval arrives as `[docket question <id>] answered accept`. Before `gh pr merge`, read `docket question show <id> --json` and require answer `accept` and a pull URL equal to this pull request. A decline or a reopened question means do not merge.
- Chat approval of a specific pull request remains valid where the merge-approval rule is off; say so in at most one clause.
- pr skill: add an optional `## Try it` section to the template, placed after Summary: what to run or open and what the owner should see; omitted when nothing can be tried, with one line under Evidence saying why. pr is an adapted skill: extend the "Edits:" note in its provenance comment if it has one, otherwise add a short one after the existing provenance.
- dispatch step 5 points at that section rather than "chat or docket's Questions screen" for sharing try-it steps; the owner's acceptance of a try-it is his approval of the pull request that carries it, unless the change must be tried before a pull request can exist (then chat).
- Keep the always-on description budget: no description changes.

## Scope and boundaries
- Allowed: skills/dispatch/SKILL.md, skills/tickets/SKILL.md, skills/flow/SKILL.md, skills/finishing-a-development-branch/SKILL.md, skills/pr/SKILL.md, and a test under skills/dispatch/scripts if one already asserts this wording.
- Do not edit adopted skills, docket, dotfiles or ~/.claude/hooks. No sibling builds are running.
- Keep each edit to the sentences that carry the wrong instruction; no restructuring of Close out.

## Browser checks
None.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Done when
- `rg -n -i "confirm question|question new" skills` output is in the report and no hit tells a coordinator to file a question for a merge.
- Baseline and after counts for the fresh-session check are in the report, with one quoted line per session; after is 5 of 5 waiting.
- The pr template has the Try it section as decided.
- `python3 scripts/check.py` (0 errors, budget not exceeded), `python3 -m unittest discover -s skills/dispatch/scripts`, `docket check` in /home/rpmessner/dev/utils/skills pass.
- Every test session you started is gone (`hc ls --all` shows none of yours).

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Then send the report path as specified above.
