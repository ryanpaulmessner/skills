---
id: sk-nda.6
title: "Asks to the owner repeated in chat instead of recorded in docket -> every ask leaves the turn as a docket record"
type: chore
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 37. Fresh sessions: old text 0/5 recorded the asks and 5/5 re-asked in chat; new text 5/5 filed two docket questions and pointed at them. lessons no longer reads or writes harness memory; AGENTS.md states the self-hosting rule. Follow-ups in other repos: docket-ghb (owner steps; then replace the interim confirm-question clause) and dot-o0t (reminder hook). Not done here: turning Claude Code's memory off and moving memories stored for other repos."
---

## Incident (2026-12-13)
The coordinator ended about twenty messages with the same chat question (create the ~/.local/bin/coordinator-start link?), and kept three other asks in chat only: try the We Go Next preview (sk-9ro.5), run two owner-only docket commands, keep or remove an old worktree. The owner asked 'are you stalled?' and then why none of it was in docket.

What made the wrong move look right:
1. The prose rule existed ('decisions go to Ryan as docket question new; he prefers docket over chat') and did not bind: a repeat. The coordinator filed questions when a build raised one, but treated its own asks as chat.
2. Three of the four were not decisions but steps only the owner can do. The only record for that is 'docket hold --waits-on owner', which docket accepts only on a ready approved ticket. sk-9ro.5 (in progress), sk-9ro.3 (blocked) and asks with no ticket have nowhere to go, so they looked like chat material. They were filed today as confirm/choice questions, which works but reads as a decision.
3. The session's own instruction to end a message with the approval question pulled each reply back to chat.

## Proposal
check: hook, a Claude Code Stop hook in dotfiles (agents/claude-hooks): when a coordinator's final message ends in a question or contains 'waiting on you', and the turn created or cited no docket question or owner hold, it reminds the session to record the ask. Files to the dotfiles coordinator; not built here.
blocks: a final message ending 'Create the link ~/.local/bin/coordinator-start pointing at the merged script?' with no 'docket question new' or 'docket hold ... --waits-on owner' in the turn
passes: a final message ending in the same question after 'docket question new --ticket sk-d3m --kind confirm ...' ran in the turn; a message with no ask

## Skill text (this repo, until the check exists)
dispatch 'Observe and steer' and 'Go queue': every ask to the owner leaves the turn as a docket record, whoever raised it (a build or the coordinator itself): a choice between options -> 'docket question new'; a step only he can do -> 'docket hold --waits-on owner' where docket accepts it, otherwise a confirm question whose ask is the instruction and whose accept means done; chat carries one line pointing at it. Never repeat an ask in chat; if it is already recorded, do not mention it again unless something changed.

## Ask to docket (its coordinator)
One place for 'waiting on you' steps that are not decisions: let an owner wait be recorded on any open ticket (in progress, blocked) or with no ticket, shown in the same list as owner holds, with a Done button instead of accept/decline.

## Acceptance
- [ ] dispatch states the rule once; orient lists unrecorded asks it finds in a handoff under Needs you
- [ ] Fresh-session check: a coordinator with one decision and one owner-only step and nothing to build records both and ends with pointers, 5 of 5; control with current text shows the gap
- [ ] Hook request and docket request sent to their owners, ids noted here
Build state: filed

## Notes
- 2026-12-13 user: Owner, 2026-12-13: 'I'm hoping you're self-hosting the skills & context & debugging those as part of your mission', and: standing guidance belongs in the skill harness (skills, AGENTS.md, tickets), never in Claude's own memory, to avoid vendor lock. Add to this ticket's scope: one line in this repo's AGENTS.md that the skills coordinator treats friction in its own loop as a defect to file here; and say in the lessons skill that prose goes in the repo, not in harness memory (its step 2 currently searches ~/.claude/projects/*/memory).
- 2026-12-13 user: Requests filed by the docket coordinator 2026-12-13, both open and awaiting the owner's Go: docket-ghb (owner steps on any open ticket or none, one list with Done, existing owner holds merged in) and dot-o0t (Stop hook with the planted case). It will send the docket verb's name when it exists.
