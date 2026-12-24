---
id: sk-xr6.7
title: "Spec phase 2: the Elixir runner as foreman"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["sk-u5k","sk-xr6.1","sk-xr6.2","sk-xr6.3","sk-xr6.4","sk-xr6.5","sk-xr6.6"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-19
close_reason: "Merged in PR 234: phase-2 factory runner spec and design pack, with the owner's D1-D6 answers as decisions 34-39. Next: foreman repo onboarding (owner, in its main checkout), sk-k6c, then to-tickets for the runner build."
stage: "close-out"
---

## For you
Write the phase-2 spec: a deterministic runner in Elixir (OTP supervisors, timed state machines) takes over the routine paths the phase-1 stage logs show, with agents and Ryan keeping judgment and gates. Start only after the 10-build bar (spec decision 6).

## Why now
Phase 1 of the approved factory spec (sk-q-513162cfe0b2273f, breakdown sk-q-9336feedabb90a82). Spec: docs/specs/factory.md (pack: docs/specs/factory.design.md).

## Touches
A new spec in skills; no code.

## Leaves alone
Phase-1 behaviour.

## How to check
A spec approved by Ryan with its design pack, naming which paths move to the runner from the tally's evidence.

## Risk or cost
Product decision; Ryan runs /tight-spec for it.

## Visual change
No

## Details
Spec decisions 1, 6 and 7.

## Notes
- 2026-12-19 user: Step sk-s-54dd95d9128f2ca3 marked done with the tight-spec interview started in issue chat t2xy (Q1 open). No spec yet. Plan: t2xy records each answer as a note here; when the interview ends, the coordinator launches a docs build to write docs/specs/factory-runner.md and its design pack from those notes.
- 2026-12-19 user: In progress in issue chat t2xy (tight-spec interview with the owner); not a build. The coordinator launches the spec-writing docs build when the interview ends.
- 2026-12-19 user: Owner answered Q1 (sk-q-1011c4bf1c7618f3): A. The runner owns the whole stage machine, mechanical steps only: select, prepare, launch, publish, the wait for Approve, integrate and close-out. It calls a builder agent for build and design, and a reviewer agent for review and correct. Recovery, fallback and holds stay with an agent until their events are logged.
- 2026-12-19 user: 2026-12-19 owner-chat: owner asked where the runner lives. Not decided by phase 1. Recommendation (not yet an owner decision): its own repo (e.g. ~/dev/utils/factory), not docket (Rust; 'Herdr runs, docket records' puts glue in neither tool) and not skills (skills and small scripts). It reads factory.yaml and worker files from skills, talks to docket via its CLI and Herdr via hc, and replaces launch.py/loop_record.py paths one at a time. Settle in the phase-2 spec.
- 2026-12-19 user: 2026-12-19 owner: the runner goes in the rpmessner/foreman repo, repurposed; its current main kept on a protected legacy branch. Retiring foreman first is sk-k6c (blocks this).
- 2026-12-19 user: Owner answered Q2 (sk-q-bbe08f5f873470ae): A. No standing coordinator. The runner starts a fresh reviewer agent per judgment call and takes back a fixed-shape verdict (pass, findings, sent back). For anything it has no rule for, it stops that build, records a hold and starts a recovery agent with the build's record.
- 2026-12-19 user: Owner answered Q3 (sk-q-d8edc104eaf1b61a): A. Coordinator work outside builds splits by what starts it. Work a build record starts (new-work tickets from a report, the README at epic close) is done by an agent the runner starts at close-out. Work that starts from the owner talking (orient, lessons, small changes) stays in owner-chat.
- 2026-12-19 user: Owner answered Q4 (sk-q-e55b6ddc56b7aebf): A. The Elixir runner owns stage, timing and supervision and runs the existing dispatch script commands (launch, publish, approved, merge, retire) as its effects, reading exit codes and JSON. The scripts stay the one implementation of each step; no port is committed to.
- 2026-12-19 user: Issue-chat finding after Q4 (agent reading of skills/dispatch/SKILL.md and closeout.md, not an owner decision): three writing jobs sit inside stages Q1 called mechanical and have no script: the brief fills file at prepare (launch.py go --from), the PR body builds/<ticket>/pr.md and title at publish, and the retire --close evidence text at close-out. Also by hand today: startup confirmation within 60 seconds, running the gh pr merge line that closeout.py approved prints, small merge-conflict fixes, try-it preview and recording, and copying design images to pr-assets. Proposed default, played back to the owner in chat: the runner starts an agent for each writing job, as with review (Q2: A).
- 2026-12-19 user: 2026-12-19 owner picked foreman-survey inputs for the phase-2 spec (sk-q-7e3bedf127a31a55; docket notes/2026-12-19-research-foreman-feature-survey.md): (3) port Foreman.Fsm (lib/foreman/fsm*.ex, ~500 lines, compile checks, claimed vs observed events, effects as data, generated Mermaid) as the runner's state-machine helper; (4) the blueprint is the authority and the runner's machines are generated from it with a digest check, plus the fork's state/stage/edge rules (fork spec decisions 10-15, copied by sk-u5k); (9) non-negotiables from foreman's worst bugs: run from a release not a live checkout, a hard timeout on every external command, 'result unknown' not 'not saved', a failed attempt never blocks retries, stop only processes it started, Herdr events not screen scraping.
- 2026-12-19 user: Owner answered Q5 (sk-q-51b74b26feda4dd8): A. Watch first, then skills, then the rest. The runner first follows skills builds that coordinators still run and records the step it would have taken; after a set number of builds with no disagreement it runs skills builds itself, and the other repos follow after a second clean run.
- 2026-12-19 user: Owner answered Q6 (sk-q-4895ab736a4a6bf1): accept, all four points. (1) Watching ends when the runner has followed 10 skills builds from select to end and agreed with the coordinator on every stage change in the last 5. (2) The other repos move after the runner itself has run 5 skills builds from select to end with no hold for a missing rule. (3) A disagreement while watching is filed as a ticket and resets the count of 5. (4) During watching, coordinators also log recovery, fallback and hold events and stamp review separately from build.
- 2026-12-19 user: Owner answered Q7 (sk-q-1c2e20a9e9e018e6): A. The runner lives in the skills repo as a Mix project in its own folder beside factory/ and the dispatch scripts; the skills gate runs its tests. Issue-chat default played back with Q7 and not rejected (agent call): the runner keeps no database and rebuilds each build from the stage log in docket records on start.
- 2026-12-19 user: Owner answered Q8 (sk-q-f4d219a1113ec930): A. The runner runs in one visible Herdr terminal and prints a line per stage change, hold and agent it starts. docket park, build limits and holds stop it as they stop coordinators today; closing the terminal stops it and restarting resumes from the records. No change to the docket window. Issue-chat default played back with Q8 and not rejected (agent call): one runner per machine covers every tracked repo (a supervisor per repo, a state machine per build) and replaces the global coordinator.
- 2026-12-19 user: Owner answered Q9 (sk-q-76e3201836b4008a): A. For a question from a build, the runner starts a fresh agent with the question, the brief and the ticket. It answers the build only when the brief, spec or records already settle it, citing which; otherwise it files a docket question for the owner. The runner relays the owner answer to the build.
- 2026-12-19 user: Owner answered Q10 (sk-q-64efa2104e0b3e09): accept, all eleven defaults listed in that question (agents for the three writing jobs; start check and the printed merge line as runner steps with Approve on the current head unchanged; conflicts, try-it and design images stay agent work; no database; one runner per machine replacing the global coordinator; the runner takes only factory-graph steps, anything else is a hold and a recovery agent; every started agent is a factory worker with a worker file; coordinator-start and dispatch stay as by-hand fallback until all four repos move; docket window, ticket format, Herdr, the three gates, chat sessions and the Python scripts unchanged; done when each of the four repos has had a runner build from select to end and the last 5 runner builds had no missing-rule hold; table plus pure step, model-checked against factory.yaml, merge-approval check rerun).
- 2026-12-19 user: Tight-spec interview finished in issue chat: Q1 to Q10 all answered by the owner in docket (sk-q-1011c4bf1c7618f3, sk-q-bbe08f5f873470ae, sk-q-d8edc104eaf1b61a, sk-q-e55b6ddc56b7aebf, sk-q-51b74b26feda4dd8, sk-q-4895ab736a4a6bf1, sk-q-1c2e20a9e9e018e6, sk-q-f4d219a1113ec930, sk-q-76e3201836b4008a, sk-q-64efa2104e0b3e09). No spec file written yet; draft path docs/specs/factory-runner.md with docs/specs/factory-runner.design.md. Evidence for the spec, from loop_record.py tally and the stage logs on 2026-12-19: skills 20 builds with a stage log, 13 whole flow; docket 22 and 12; 0 off-graph steps; last 5 clean in both. Gaps the spec must state: 0 event rows in 275 (recovery, fallback, holds, needs-coordinator never logged); build to review and review to publish share a timestamp so review time is not measured; 42 starts against 24 ends, not yet sorted into in flight and abandoned; try-it never taken. Not asked and left to the spec writer or builder: folder name of the Mix project, the set and names of new worker files, verdict and hold record shapes, how the runner learns of docket events (notices or polling).
- 2026-12-19 user: Coordinator: interview finished (t2xy). Spec build briefed (fills ready) but blocked by open sk-k6c and sk-u5k. Asked the owner whether sk-k6c still blocks given Q7 (sk-q-6ecfcbdaf8207800). Launch the docs build for docs/specs/factory-runner.md and its pack once the remaining blockers close.
- 2026-12-19 user: Owner answered sk-q-6ecfcbdaf8207800 (written): 'i have ohter remotes for foreman code, so we can reuse the rpmessner foreman github remote, but we can build the new foreman runner from scratch, i'd rather not use any legacy code, except the fsm which you can use if you need it (or other helper code, but don't waste a lot of time reading through its codebase)'. Coordinator reading: the runner lives in the rpmessner/foreman GitHub repo, written from scratch; this supersedes Q7's skills Mix project folder. Only Foreman.Fsm and small helpers may be ported. sk-k6c no longer blocks the spec (removed); sk-u5k still does.
- 2026-12-19 user: [instruction 7c938438bc84] Two research notes from owner-chat t2km subagents, untracked in the main checkout; please commit them the same way as PR 211, generalising local details. (1) notes/2026-12-19-research-orchestration-efficiency.md: efficiency options for the Herdr, docket and runner layers, judged against the sk-52z.1 baseline, with adopt, trial or skip for each. It is input for the phase-2 runner spec interview (t2xy): fixed model and effort per stage, structured handoff packets for reviewers, picking the account by remaining quota, cutting the wait for owner approval; skip routers, batch APIs, best-of-N and calling Jev from the runner. (2) notes/2026-12-19-research-pi-community-packages.md: community use of the Pi and Jev packages. For dot-wzh: the pi-subagents 0.69.0 typebox warning is fixed in 0.90.0, and jev-route forces the 0.69.0 pin.
- 2026-12-19 user: [instruction 7c938438bc84 acting] redacting two research notes for a records PR
- 2026-12-19 user: [instruction 7c938438bc84 done] PR 222 holds both notes (redacted: home paths, own spend figures); awaiting Approve
- 2026-12-19 user: 2026-12-19 owner: the new foreman (the Elixir runner) is built in ~/dev/utils/foreman (a fresh checkout of rpmessner/foreman once sk-k6c moves the old main to legacy). The old checkout is now ~/dev/utils/foreman.old; docket's registry entry for the old project points there.
- 2026-12-19 user: 2026-12-19 owner accepted sk-q-9c758ac40537f025: the spec waits only on sk-u5k; sk-k6c no longer blocks the spec and must block the first runner build ticket instead (to-tickets: add that edge when the build tickets are filed).
- 2026-12-19 user: Owner answered the spec's six decisions: D1 A (sk-q-c404f9d27eae12d2), D2 A (sk-q-46302318f74f1c8b), D3 B (sk-q-8720a367463d706a), D4 A (sk-q-b2c2b95c77fbcfac), D5 A (sk-q-849f577131bcf441), D6 A (sk-q-a63ce45e1b0f6714). Sent to the build as round 2.
- 2026-12-19 user: 2026-12-19 owner picked (sk-q-cacf382fabb91896 item 1): borrow OpenAI Symphony's reconcile rules for the runner: reconcile before starting anything new, a stall timeout, capped backoff, a distinct end reason per attempt, clean up worktrees of closed tickets. Read its Elixir reference (github.com/openai/symphony SPEC.md); don't fork it. Source: notes/2026-12-19-research-agent-stack-landscape.md.
