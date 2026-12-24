---
id: sk-4wr.8
title: "Trial the pair in skills and connect it to the inbox"
type: task
status: closed
priority: 2
parent: sk-4wr
blocked_by: ["sk-4wr.1","sk-4wr.2","sk-4wr.3","sk-4wr.4","sk-4wr.5","sk-4wr.6","sk-4wr.7"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-17
close_reason: "Merged in PR 154: trial.md Result lines (1,3,4,5 PASS; 2 PARTIAL; 6 not proven) and README 'Chat and coordinator'. Unproven parts filed as sk-3k1."
---

## For you
A day of real work in skills with the pair, with a report of what held and what did not, before docket adopts it.

## Why now
You chose the split on 2026-12-15 (sk-q-e3cbe037e7ad771e): a chat session plus a coordinator loop, one pair per repo, tried in skills first. The design is builds/sk-rep/plan.md.

## Touches
A trial checklist and its results; how chat links existing inbox messages (docket-y88) instead of copying them; the README section for the two roles (epic close).

## Leaves alone
The docket repo workflow until the trial passes.

## How to check
You get an answer from chat during a gate; a stop reaches the right build; the coordinator is restarted mid-day and every decision still exists once; chat is closed and a build question still reaches you.

## Risk or cost
Small. Needs your time on the trial day.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-16 user: PR 129 merged the checklist and the chat inbox rule. The trial day, its results and the README section remain.
- 2026-12-16 user: For the trial day, a sixth thing to try (not in trial.md): tell chat to file something you want, in your own words. Expect a ticket id, 'approved from your message', and Undo in Work approvals for 30 seconds. docket-79v.2 is installed (2026-12-16); the allowed path has never run with a real owner-chat session. Evidence: docket show <id> --json has go.by owner_request and the quote; go-state.py never exits 1 during the window.
- 2026-12-17 user: Trial step sk-s-cfdf0ee09afa5617 marked done 2026-12-17 05:48 UTC with no report. Chat session 56ab735c (t2b8) evidence: the owner could not find the chat pane (led to sk-lu6 and the tab names in sk-mdw); chat filed and cited question sk-q-d625c20678d7a086 after the recorded-asks reminder; chat answered how to start a pair for another repo. None of the five trial.md checks (talk during a gate, stop the right build, restart mid-day, chat closed, Pi turn end) nor the owner-request check were exercised; no Result line can be filled from evidence.
- 2026-12-17 user: Check 5 stand-in, 2026-12-17 06:50-06:53 UTC: closed chat t2b8, started Pi chat t2fv (role=owner-chat, session-agent=pi, session 7bf21674) headless; sent it a real undecided choice as the coordinator standing in. Pi refused to pose it: a coordinator-originated question is the coordinator's to file (chat.md), not an owner ask. No guard reminder in its session file and no question filed, which is correct for that turn. Conclusion: checks 2 (stop that build), 5 (Pi turn end) and 6 (file in your own words) test chat's handling of the owner's own words; a coordinator stand-in cannot pass them, by chat's own rules. Check 3 needs the coordinator closed by someone else. Checks 1 (answer during a gate) and 4 (build question with chat closed) the coordinator can run. Restored a Claude chat t2fx (fresh session e1829b60; the headless start left its tab named 'skills / 3', not 'chat').
- 2026-12-17 user: Owner chose (sk-q-00786cb81eb78d91): a step at the next publish. Plan: when the next build's publish starts, the coordinator posts one step (machine ryanpc, skills space, chat tab) with the exact lines for checks 2, 3, 5 and 6, and runs checks 1 and 4 itself on the same day.
- 2026-12-17 user: Owner marked step sk-s-hold-sk-4wr.8-1797518921581009093 done: 'this kind of step is not workable'. New plan: coordinator filed sk-4wr.11 (headless pair start leaves chat tab unnamed; Go through epic sk-4wr) and launched it (t2g0). Its publication gate hosts the trial: when it starts, the coordinator posts one concrete step with the exact lines for checks 2, 3, 5 and 6, and runs 1 and 4 itself.
- 2026-12-17 user: Trial 2026-12-17 15:06-15:10 UTC during sk-4wr.11 publish. Check 1 PASS: coordinator asked chat t2fx at 15:06:44Z what the build found; chat answered from builds/sk-4wr.11/report.md at ~15:07Z while gates still ran. Step sk-s-87b78e0b8888aea5 result (15:09:52Z): 'both commands focused the chat tab in the skills space'. No stop instruction was recorded (instruct.py pending empty), so check 2 was not exercised; check 3 and 5 starts found the live pair and only focused chat (coordinator t75 and chat t2fx were still open), so they were not exercised either; check 6 no evidence. Also seen: chat told the owner #151 was unapproved; it was approved and blocked by GitHub's GraphQL rate limit (docket pull show 'unavailable').
- 2026-12-17 user: Trial rounds 2-3 (Pi scratch pair, builds/sk-4wr.8/report-r2.md, report-r3.md): 3 PASS, 5 PASS; 2 PARTIAL (stop blocked submission; hold refused: 'hold requires a ready approved ticket', scratch had no Go); 6 not provable by a stand-in (chat correctly treated build-sent text as forwarded); 4 FAIL: ask.py refuses all asks in a repo with no pull-request source -> sk-4wr.12 (building t2gg, reruns check 4). Claude chat path for 2/3/6 unproven (trust dialog in scratch).
