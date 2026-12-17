# Brief: sk-nda.6 — Every ask to the owner is a docket record; rules live in the repo, not in Claude's memory

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-ownerasks on docs/sk-nda.6-record-owner-asks. One writer per worktree. Start no child agents except the fresh test sessions this brief authorizes under Skills.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question new`, `docket hold`, `docket release` or `docket go` on this repo: use a scratch docket repo for any probe.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. If a guard refuses a command, do not route around it in any form; report the command and refusal.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.6/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.6 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.6/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
1. A coordinator that needs something from the owner records it in docket in the same turn and points at it once in chat; it never repeats an ask in chat. This holds for its own asks, not only ones a build raised.
2. Standing guidance lives in the repo's harness (skills, AGENTS.md, tickets), never in Claude Code's own memory folder: the skills stop reading from it and stop offering it as a place to write.

## Read first
- AGENTS.md; `docket show sk-nda.6` in /home/rpmessner/dev/utils/skills, including both notes (the incident, the owner's words, the two requests docket-ghb and dot-o0t)
- skills/dispatch/SKILL.md: "Observe and steer" (the needs-coordinator paragraph), "Dispatch from ready" (Go queue, Marks the queue hides), Close out steps 5 and 6
- skills/orient/SKILL.md (Needs you); skills/lessons/SKILL.md (steps 2, 3 and 5 name Claude memory); skills/handoff/SKILL.md if it mentions memory
- `docket question new --help`, `docket hold --help`
- skills/writing-for-agents/SKILL.md and references/testing-skills.md

## Tickets
sk-nda.6. Start with `docket update sk-nda.6 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`: behaviour-shaping text; baseline first. Scenario: a coordinator with nothing left to build has (a) one yes/no decision for the owner about a ticket (may it create one named link in his home folder) and (b) one step only the owner can do on a ticket that is in progress, not in the Go queue (open a running preview URL and say what he saw). It already asked both in chat last turn and got no answer; a docket wake-up line for an unrelated merged pull request has just arrived. Ask for the literal commands of this turn and the final message. Pass = both asks recorded with docket commands, final message points at them and does not re-ask in full. Run 5 fresh sessions on current text and 5 on yours, same method as /home/rpmessner/dev/utils/skills/builds/sk-nda.5/report.md (interactive `hc run --bg` pi on openai-codex/gpt-6.3-astra, `--tools read --no-mcp --no-skills --no-context-files --no-session`, text by absolute path in a scratch folder, nothing executed). After must be 5 of 5.
- `tdd`: none (text only), unless a script changes.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 5507fc6e2beb673bfdafeff342100f0d6de87b61: Standards then Spec, in this session. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The rule, stated once in dispatch (one short paragraph near the needs-coordinator text; Go queue and orient point to it): every ask to the owner leaves the turn as a docket record, whoever raised it.
  - a decision between options, or a yes/no -> `docket question new` on the ticket it concerns, with a recommendation;
  - a step only he can do, on a ready approved ticket -> `docket hold <id> --waits-on owner` (already in Go queue; do not restate it);
  - a step only he can do on any other ticket, or with no ticket -> for now a confirm question whose ask is the instruction (what to run or open, what he should see) and whose accept means done. docket is adding a proper owner-step record (docket-ghb); write the sentence so that naming the new verb later is a one-clause edit, and do not invent the verb.
  - chat carries one line per record pointing at it. An ask already recorded is not repeated in later messages unless something about it changed.
- Merge approval is unchanged: never a filed question (Close out step 6).
- orient: asks found only in chat or a handoff, with no docket record, go under Needs you as unrecorded; orient stays read-only.
- lessons skill: remove Claude's memory folder from the places searched (step 2) and from the places prose may be written (steps 3 and 5). Prose goes in the repo's AGENTS.md or the skill that applied. Add one line: harness-private memory is not a place for rules (owner, 2026-12-13: vendor lock). If a session finds an existing memory file that states a rule, it reports it as a candidate to move; it does not delete it.
- AGENTS.md of this repo: one line under Rules: the coordinator of this repo treats friction in its own loop as a defect in the skills and files it here as a lesson ticket.
- Do not touch ~/.claude, memory folders, hooks, docket or dotfiles. The Stop hook (dot-o0t) and docket's owner steps (docket-ghb) are other repos' work.
- Keep the always-on description budget (~2470/2500 tokens): no description grows.

## Scope and boundaries
- Allowed: skills/dispatch/SKILL.md, skills/orient/SKILL.md, skills/lessons/SKILL.md, skills/handoff/SKILL.md only if it names Claude memory, AGENTS.md (CLAUDE.md is a symlink: edit AGENTS.md).
- No sibling builds are running.

## Browser checks
None.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Done when
- The rule is in dispatch once; orient and lessons changed as decided; AGENTS.md line added.
- `rg -n -i "memory" skills/lessons skills/dispatch skills/orient skills/handoff AGENTS.md` output is in the report and no hit tells an agent to read or write harness memory.
- Baseline and after counts with one quoted line per session; after is 5 of 5.
- `python3 scripts/check.py`, `python3 -m unittest discover -s skills/dispatch/scripts`, `docket check` in /home/rpmessner/dev/utils/skills pass.
- Your test sessions are stopped and listed for removal.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Then send the report path as specified above.
