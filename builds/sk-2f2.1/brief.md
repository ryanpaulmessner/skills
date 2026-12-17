# Brief: sk-2f2.1 — Port the three pstack changes the sk-l6u review recommends

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-pstack on feat/sk-2f2.1-pstack-ports. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills. Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator or your own authorized children.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-2f2.1 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-2f2.1/report.md, not inside this worktree. Then run `hc send t75 "[sk-2f2.1 report] /home/rpmessner/dev/utils/skills/builds/sk-2f2.1/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The house principles, diagnosing-bugs and tdd skills carry the three upstream improvements the review recommends, each kept only if a check shows it changes what an agent does.

## Read first
- AGENTS.md (provenance rules for adapted and merged skills) and catalog.toml entries for principles, diagnosing-bugs, tdd
- reports/2026-12-13-pstack-review.md: the whole file; it has the exact replacement text and one check per port
- reports/2026-10-29.md for the digests; sources are read-only in ~/dev/utils/skill-sources/ (never edit, never fetch)
- skills/writing-for-agents/SKILL.md and its references/testing-skills.md: the method for the checks
- `docket show sk-2f2.1` in /home/rpmessner/dev/utils/skills

## Tickets
sk-2f2.1. Start with `docket update sk-2f2.1 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: none: these are skill documents; the review's per-port check is the test.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8706bd536628df1b4098380d92c62c229132455d: Standards then Spec (the ticket above), plus Risk for shared config or hooks. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for any skill text you change.

## Decisions already made
- Port: principles (premise test, pre-run decision threshold, crash recovery by evidence), diagnosing-bugs (both distinctions), tdd. Skip: tight-spec, implement, and the two principle cuts. Do not revisit the skips.
- For each port run the review's check in fresh context, without the new wording and with it. This brief authorizes child agents for that purpose only: fresh `pi` sessions you start with `hc run --bg` in a scratch directory under /tmp (not in any repo), one task each, read-only, no tools beyond answering; kill and remove each one you started when it has answered. The review asks for at least five runs per condition; if that is too slow, do three per condition and say so. Drop a port whose baseline never shows the failure, and say which.
- Do not bump the pstack pin in catalog.toml; the pin already covers these commits. Update provenance comments to name the commits ported.

## Scope and boundaries
- Allowed: skills/principles/ (SKILL.md and the three references named in the review), skills/diagnosing-bugs/SKILL.md, skills/tdd/ (the file the review names), catalog.toml only if a `from` ref must change.
- Keep the always-on description budget: `python3 scripts/check.py` must stay within 2500 tokens (it is at about 2468; description edits are the only thing that moves it).
- Sibling builds running now: skills-guardtests (pi/house-guard), skills-gostate (dispatch, orient), skills-rounds (tight-spec, grilling), skills-apps (devserve). No file overlap expected.

## Browser checks
None: no user-facing page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
- Each kept port applied as the review words it, or the difference explained.
- A table in the report: port, runs without, runs with, kept or dropped, one line of evidence each.
- Every child session you started is gone (`hc ls` shows none of yours).
- `python3 scripts/check.py` and `docket check` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Then send the report path as specified above.
