---
id: sk-06v
title: "go-state.py fails on docket-cl2's new pickup values (turn_ended, build_blocked, build_error)"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 69: go-state.py accepts turn_ended, build_blocked and build_error, lists them from docket stalled as needs_attention or skipped; launch start refuses with the terminal named; 164 tests pass; fresh sessions 5 of 5 read the terminal. Live run against docket-cl2 follows its install."
---

docket-cl2 (pull request pending in docket, not installed yet) adds three pickup values to 'docket ready --go --json' and three accounted.kind values to 'docket stalled --json': turn_ended (live build terminal whose native status is done or idle), build_blocked, build_error. Their accounted object has 'terminal', not root/why.

Today go-state.py line 110 raises on any pickup outside unclaimed/building/held/waiting_on_you, so once docket-cl2 is installed every wake-up with an idle build exits 1 (state unknown) and the Stop hook stops checking.

Scope:
- go-state.py: accept the three values and count each as work (not accounted), like unclaimed. Print them under a key such as needs_attention: [{id, pickup, terminal}] so the coordinator reads the terminal this turn. Still raise on a value it has never heard of.
- launch.py start already refuses anything but unclaimed, which is the wanted behaviour (no second build); add a test naming the three values and make the refusal say to read the terminal.
- SKILL.md Go queue / launch.md / orient: one clause, each of the three means read that terminal now (report, question or error), never launch another build. SKILL.md is at its byte cap.
- Must land before docket-cl2 is installed, or be tolerant of both old and new docket.

Open point sent to t1fx: a ticket whose build has reported and whose pull request waits on the owner still has an idle terminal until retire; waiting_on_you must win over turn_ended or the coordinator can never stop while the owner decides.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: t1fx 2026-12-14: docket-cl2 stays unmerged and uninstalled until this is merged. Precedence going into cl2 round 2: working > waiting_on_you (open question, owner step, pull approval) and held with a wait target > turn_ended / build_blocked / build_error, in both stalled kind and ready pickup. t1fx sends the final table. docket-fow will add a further not-accounted kind for an aged hold with no wait target; name to follow. Build this tolerant of that: unknown values still fail, but the accepted set lives in one table.
- 2026-12-14 user: t1fx 2026-12-14: docket-fow adds no new JSON values. A hold with no wait target older than one hour becomes kind 'stalled' (with the hold's reason); a hold waiting on the owner reads pickup 'waiting_on_you' with hold.reason even when claimed and nothing is running. It installs together with docket-cl2. So the only new values to accept are turn_ended, build_blocked, build_error.
- 2026-12-14 user: t1fx 2026-12-14, cl2 round 2 result (not installed). Order per ticket: working build > existing waits and reviews (open question, owner step, owner hold => waiting_on_you; ticket hold => held; open pull request on the ticket's branch => in_review) > turn_ended / build_blocked / build_error. 'stalled --json' reads pull requests; 'ready --go --json' and capacity are offline (ready rows carry pulls_checked: false), so with only a pull request open, ready still shows the stopped kind. So: go-state.py must take the accounted/not-accounted decision for these three from 'docket stalled --json' (and treat its 'skipped' pull request read as unknown, not as stalled), not from ready pickup; in_review is also a kind to accept. docket-s2p and docket-fow are installed already.
