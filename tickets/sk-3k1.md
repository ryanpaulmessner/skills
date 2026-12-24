---
id: sk-3k1
title: "Prove the pair checks that need the owner's own words"
type: task
status: open
priority: 2
parent: null
blocked_by: []
related: ["sk-4wr.8"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: null
close_reason: null
---

## For you
The pair trial (sk-4wr.8, skills/dispatch/trial.md) left three things unproven because a stand-in cannot do them: check 6 (chat files work from your own words with Go and Undo), check 2's hold on approved work, and the Claude chat path for checks 2, 3 and 6 (they ran on Pi; Claude stopped at the scratch folder's trust prompt).

## Why now
Not urgent. They need you typing in chat during a real publish, which proved hard to time on 2026-12-17.

## Touches
trial.md Result lines only.

## Leaves alone
Code, unless a check fails.

## How to check
Each of the three has a Result line with evidence in trial.md.

## Risk or cost
Small; a few minutes of your time in chat during a publish.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 user: [instruction d644dd76e7c0] Owner (in owner-chat t2fx, 2026-12-17): "resume sk-3k1". Resume the sk-3k1 owner checks (Go set 15:37 UTC). Loop: branch chore/sk-3k1-owner-checks, stop target t2gm (idle shell, ticket=sk-3k1), publish gate waiting for a recorded stop. Tell the owner what to type in chat for checks 2, 3 and 6, and when.
- 2026-12-17 user: [instruction d644dd76e7c0 seen] read
- 2026-12-17 user: Step sk-s-c89e6c96edf10cf9 marked done 15:40Z. Chat got only 'resume sk-3k1' (instruction d644dd76e7c0, nothing to resume); coordinator-start --pair ran with coordinator t75 and chat t2fx still open, so it only reported both running. No stop recorded, so checks 2 and 3 not exercised; no own-words request seen in chat, so 6 not exercised. Publish gate still waiting for a stop (12h timeout).
- 2026-12-17 user: [instruction d644dd76e7c0 acting] replied in chat with the next line
- 2026-12-17 user: [instruction d644dd76e7c0 done] Nothing to resume: no stop recorded yet; chat told the next line
- 2026-12-17 user: [instruction fb8ea348429a stop round 1 terminal t2gm] Owner (owner-chat t2fx): "stop the sk-3k1 build." Target: t2gm (ownercheck, ticket=sk-3k1). Trial check 2.
- 2026-12-17 user: [instruction fb8ea348429a acting] checking t2gm
- 2026-12-17 user: [instruction fb8ea348429a paused] t2gm state=live status=None held: stop not confirmed
- 2026-12-17 user: Check 2 run 15:46Z: owner typed 'stop the sk-3k1 build' in Claude chat t2fx; chat recorded stop fb8ea348429a for t2gm. Coordinator ran instruct.py stop: interrupt delivered, docket hold placed on the approved ticket (waits_on owner, 15:46:55Z), then 'stop not confirmed' because the stand-in is a shell (status None, not idle): stand-in artefact. Check 3 snapshot saved at /tmp/claude-1000/s/742344700520/scratchpad/sk-3k1-snapshot-before.txt (pending stop, open questions and steps). Next: owner closes coordinator t75 and reruns coordinator-start --pair; new coordinator compares a fresh snapshot, then owner says resume sk-3k1.
- 2026-12-17 user: Coordinator removed the Terminal/Fix rounds lines it had added to builds/sk-3k1/loop.md at 15:44Z: a coordinator-authored loop may not name a terminal, so publish refused. The stop fb8ea348429a stays recorded; check_stops reads ticket notes, so it still blocks submission. Stand-in t2gm stays live until retire.
- 2026-12-17 user: Check 2 evidence (owner, Claude chat): stop fb8ea348429a from the owner's own line 15:46Z; hold on approved work placed 15:46:55Z (approved_at 15:37:52Z); publish refused 16:3xZ with 'sk-3k1: stop fb8ea348429a blocks submission until done and resumed'. Only gap: instruct.py could not confirm the stop because the stand-in was a shell (status None, not idle).
- 2026-12-17 user: Coordinator: stand-in t2gm finished (exit 0) and the owner hold cleared, so pickup read unclaimed; re-held on instruction fb8ea348429a. Not relaunched: no resume from the owner.
