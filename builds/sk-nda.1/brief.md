# Brief: sk-nda.1 — Remove foreman wording from the skills; rename the foreman skill to tickets

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-rename on refactor/sk-nda.1-tickets-skill. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills. Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator or your own authorized children.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.1 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.1/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.1 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.1/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A session given only the house skills picks the right ticket tool and uses docket's questions, go marks and capacity where they apply, without foreman-era wording. The skill that explains the ticket tool is called `tickets`.

## Read first
- AGENTS.md (layout, catalog rules, link.py, check.py) and catalog.toml
- skills/foreman/SKILL.md, then `rg -n -i foreman skills pi scripts AGENTS.md README.md` for every mention
- `docket --skill` (the reference for docket; do not restate it in a skill)
- `docket show sk-nda.1` and `docket show sk-nda` in /home/rpmessner/dev/utils/skills

## Tickets
sk-nda.1. Start with `docket update sk-nda.1 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: none for prose; if scripts/check.py or scripts/link.py need a change for the rename, a test or a dry-run output first.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8706bd536628df1b4098380d92c62c229132455d: Standards then Spec (the ticket above), plus Risk for shared config, public interfaces or anything every session loads. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for any skill text you change.

## Decisions already made
- Owner, 2026-12-13: rename the skill to `tickets`. Keep the variable FOREMAN_SESSION exactly as it is everywhere (its rename is ticket sk-nda.3); do not touch it.
- `git mv skills/foreman skills/tickets`; front-matter name, catalog.toml entry, every referring skill, README.md and this repo's AGENTS.md follow. Keep the description within budget: triggers only, one or two sentences.
- The tickets skill leads with docket; the foreman offline verbs become one short fallback section for repos that have tickets/ but no docket.toml. The rule 'never run foreman service verbs or start its units' stays. Adoption text (`foreman adopt`): keep only what a repo not yet cut over needs; do not invent a docket adoption flow, point at `docket init --help`.
- Add pointers (not restatements) for what the skill never mentions: questions, go marks and capacity, stages; `docket --skill` is the reference.
- Other skills: replace 'per the foreman skill' with the new name; remove wording that sends an agent to a foreman board, card or service. Adopted skills are byte-identical to upstream and must not be edited: if an adopted skill mentions foreman, list it in the report instead.
- The '<!-- BEGIN FOREMAN --> ... <!-- END FOREMAN -->' block in this repo's AGENTS.md: update the skill name inside it; keep the markers (a tool may rewrite that block) and say so in the report.
- Do NOT run `scripts/link.py --apply`: links are live for every running session and the coordinator applies them after merge. Run the dry run and put its output in the report.
- Other repos' AGENTS.md files and ~/dev/AGENTS.md also name the foreman skill. Do not edit them; list every path you find (search ~/dev, depth 4, skipping worktree copies of the same repo) in the report for their owners.

## Scope and boundaries
- Allowed: skills/ (except adopted skills), catalog.toml, README.md, AGENTS.md, scripts/ only if the rename requires it.
- Not allowed: anything outside this worktree; FOREMAN_SESSION; the pi/house-guard code.
- Builds running in this repo now, each in its own worktree: skills-guardtests (sk-bw6: pi/house-guard), skills-gostate (sk-hvo: go-state.py and the 'Marks the queue hides' paragraph of dispatch, one sentence of orient), skills-pstack (sk-2f2.1: principles, diagnosing-bugs, tdd), skills-rounds (sk-nda.2: tight-spec, one line of flow), skills-apps (sk-9ro.5: devserve), and the two launched with you: skills-coordstart (sk-d3m: a new dispatch script and the 'Wake-ups' paragraph of dispatch) and skills-weekly (sk-eqk: skills-sync, analyze-sessions). Overlap is expected and is resolved by the coordinator at close-out: keep your edits tight to what your ticket needs so merges stay small.

## Browser checks
None: no web page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
- `rg -il foreman skills` lists only: the fallback section of skills/tickets, lines containing FOREMAN_SESSION, provenance comments, and adopted skills you could not edit; the report shows the command output and explains each remaining hit.
- `python3 scripts/check.py` passes within the always-on budget; `python3 scripts/link.py` (dry run) shows the old link pruned and the new one added, nothing else.
- `python3 -m unittest discover -s skills/dispatch/scripts` and `-s skills/devserve/scripts` pass (some tests assert on brief text).
- Fresh-session check, authorized for this purpose only: start two fresh `pi` sessions with `hc run --bg` in scratch directories under /tmp, one containing a docket.toml and tickets/, one containing only tickets/, with your worktree's skills/tickets/SKILL.md given by path, and ask each which command lists ready tickets and how a question reaches the owner; record the answers; kill and remove both sessions.
- `docket check` passes.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Then send the report path as specified above.
