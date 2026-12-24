---
id: sk-xr6.34
title: "Start dispatch work only after redeeming its grant"
type: task
status: closed
priority: 1
parent: sk-xr6
blocked_by: ["docket-p9m.19.2"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-21
close_reason: "Merged in PR 308 at b0a42d6: launch.py redeems an enforced docket grant once before every start, reconciles an interrupted launch by identity, adds repin; record-only flow unchanged; seven gates passed at the published head. To confirm when docket turns enforcement on: docket ends an unused launching entry by itself (builds/sk-xr6.34/review-r2.md)."
stage: "end"
---

## For you
Every dispatch start goes through one redemption of a current docket grant: new, --self, design and finishing jobs alike. A refusal leaves the job waiting. An interrupted launch reconciles the same launch identity instead of starting a second turn.

## Why now
2026-12-20: the owner approved docket's collision-check breakdown (docket-q-6a572343102545e9). This is the skills slice, section C of docket's builds/docket-p9m.19/report.md. The spec is docket's docs/specs/collision.md (docket PR 459). Blocked by docket-p9m.19.2 (reserve exact paths when granting a slot). docket-p9m.19.3, the formal check, waits on this ticket.

## Touches
launch.py: go, start, restart, resume, round, fallback, the --self path, design rounds and finishing jobs all call one redeem step. It checks the grant (ticket, job, expiry, target and reserved paths against open PRs) and records a launch identity before spawning. A second redeem with the same identity reconciles: finds the live terminal or the recorded launch instead of spawning. Enforcement mode and record-only mode, with existing launches working in record-only. The stage log and the verify-factory-stage-log model, if launches become events. Tests.

## Leaves alone
Score-only behaviour and approval checks: these pass unchanged. Docket's grant and reservation logic.

## How to check
In enforcement mode, each of these refuses before spawning: a wrong job, a lapsed grant, a changed target, a newly overlapping PR. A race or retry can't create two turns for one redemption, including --self and fixes sent into a live terminal. End-to-end tests cover interruption before launch and after launch. Score and approval tests pass unchanged.

## Risk or cost
Medium: every launch path in every repo.

## Visual change
No

## Notes
- 2026-12-20 user: 2026-12-20 docket coordinator (t4d6), from docket-p9m.19.2 (docket PR 471, awaiting the owner's Approve; collision enforcement stays off until dispatch uses it). This is the concrete contract for this ticket.
(1) A grant with no 'admission' keeps today's flow (record-only).
(2) For an enforced grant, run 'docket slot redeem TICKET JOB GRANT_ID --json' with exactly the grant's job and admission.id. Start only on success, from the returned launch.admission.tip, and put docket.launch=<id> on the new Herdr terminal, or on the existing one before a finishing turn.
(3) A checked self start uses --self on the same redeem command. It returns the refreshed pin as admission and records the start itself.
(4) An ambiguous interruption reconciles the same identity, through 'capacity --json' (launching) and matching Herdr turn evidence, and never spawns again.
(5) Run 'docket slot launch-failed TICKET ID' only when the launcher can prove no start occurred or can still occur. A missing terminal or a transport timeout is uncertainty, not proof.
Full text: 'Proposal for Dispatch' in docket's builds/docket-p9m.19.2/report.md. The brief must quote it.
- 2026-12-21 user: 2026-12-21 coordinator t5c8: blocker docket-p9m.19.2 closed; claimed by hand for the existing build t54s (inherited, reported, never reviewed). Branch conflicts with main in launch.py; merge round sent, review follows its report.
