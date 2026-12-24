---
id: sk-52z
title: "Chart a map for the Pi harness setup, aimed at build speed"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:map"]
created: 2026-12-19
closed: 2026-12-19
close_reason: "Owner accepted closing (sk-q-4d96fd7febb313e5). Rescoped destination (gates and waits, no re-runs; sk-q-4792c6ab98413bd1) met: sk-f6d, sk-myi, docket-ngi and sk-o6g merged; research reports in main (PR 211). Open pieces continue alone: sk-wd5, dotfiles dot-wzh."
---

## For you
A wayfinder map for the Pi harness setup, aimed first at build speed: research and test the extensions, jev packages, context and compaction, and routing we load into Pi, then settle on a deliberate setup instead of what accumulated from npm searches. The map ends in an approved spec, broken into tickets with `to-tickets`.

## Why now
Owner chat, 2026-12-19. Every Pi start warns that `pi-subagents` declares `typebox` as a dependency (it should be a peer of Pi's copy), and that `pi-jev-compaction` and `jev-lens` have no TypeSafe key, so compaction falls back to Pi's built-in summary and lens runs a mock classifier. The owner also wants build speed optimized across everything and expects the build session's harness and context to be the main lever. Stage logs for 10 recent skills builds show 22 to 98 minutes from build start to review.

## Touches
- A map (epic, `wayfinder:map`) with research tickets per package and per speed lever, prototype or comparison runs, and decisions on the Pi setup per session type.
- Installed today (`~/.pi/agent/settings.json`): house-guard, pi-subagents 0.69.0, pi-jev 0.7.0, pi-jev-eye 0.2.1, pi-jev-compaction 1.0.0, pi-jev-lens 0.5.2, pi-jev-route 1.0.6. pi-web-search is in the npm folder but not listed.
- Shared with the dotfiles coordinator: `~/.pi/agent/settings.json` is not tracked in dotfiles today; tracking it and installs are dotfiles work.
- Linked to map sk-0kq (harness and model per session type, usage per account): that map picks which harness; this one decides how Pi is set up.

## Leaves alone
Changing installed packages or settings before the map's spec is approved.

## How to check
The map exists with its destination, research tickets fired, and a measured baseline of where build time goes (startup, context loading, model turns, test gates, waiting on locks).

## Risk or cost
Planning and research cost; comparison runs spend model quota.

## Visual change
No

## Details
### Destination
An approved spec for the Pi build-session setup, with a measured before and after on build speed. It covers the extensions and packages loaded, the starting context (skills, extensions, brief), compaction and routing. Speed is the median launch-to-accepted-report time on a fixed set of re-run briefs, with fix rounds counted alongside.

### Notes
- **Scope:** Pi as the build harness only, including read-only test sessions. Coordinators and chats are out. Which harness builds use stays with map sk-0kq.
- **Paid key:** a paid TypeSafe key is allowed if measured speed or quality pays for it, with its cost named.
- **Removal:** everything installed is a removal candidate except house-guard.
- **Dotfiles:** dot-9zk (track ~/.pi settings) and dot-wzh (pinned package installs) wait on this map.

### Decisions so far
- Destination grilling (owner answer sk-q-29490b1c04068cf4, 2026-12-19): yes to all proposals, with gates and lock waits as "measure here, fix elsewhere".

### Not yet specified
- How the after-run is scheduled, and which account pays for the re-runs.
- Whether the read-only test sessions get a separate, smaller setup.

### Out of scope
- Fixing test-gate time and lock waits. They're measured in the baseline (Baseline: where does a Pi build's time go, launch to accepted report?) and fixed in their own tickets.
- Coordinator and chat harness setup.
- Choosing the build harness (map sk-0kq).

## Notes
- 2026-12-19 user: Owner, 2026-12-19, owner chat: "one thing is I'd like to be able to optimize for build speed across everything, and I think that might be most effectively accomplished through the build session harness/context/etc"
- 2026-12-19 user: [instruction 5d904608e480] Owner answered sk-q-c9a7f851a2937634: the Pi harness map lives in skills. Chart it (wayfinder) here; the destination grilling is live with the owner, not a dispatch build. Bring in the dotfiles coordinator (t2j8) for tickets on tracking ~/.pi config and installs. Build speed is the first aim (note on sk-52z); link map sk-0kq.
- 2026-12-19 user: [instruction 5d904608e480 acting] charting sk-52z as a wayfinder map in skills; routing dotfiles part to t2j8
- 2026-12-19 user: Map charted in skills (owner instruction 5d904608e480, answer sk-q-c9a7f851a2937634): labelled wayfinder:map. Type stays task because its Go is a message approval, which docket refuses for an epic. Linked map: sk-0kq (which harness and model per session type, and usage per account); this map decides how Pi is set up. First aim: build speed. Destination grilling is live with the owner in owner chat t2km. Dotfiles coordinator t2j8 files the tickets for tracking ~/.pi/agent/settings.json and installs.
- 2026-12-19 user: [instruction 5d904608e480 done] sk-52z labelled wayfinder:map with note linking sk-0kq and build-speed aim; destination grilling handed to owner chat t2km; dotfiles t2j8 asked to file ~/.pi config/install tickets
- 2026-12-19 user: Dotfiles tickets for this map: dot-9zk 'Track the Pi harness settings in dotfiles' (settings.json also holds Pi-written state: lastChangelogVersion, extensionChangelogVersions) and dot-wzh 'Install Pi's packages from a pinned list in dotfiles'. Both in dotfiles Backlog, waiting on the destination; tell t2j8 when it is set.
- 2026-12-19 user: [instruction 1072ddc5b8c3] Destination settled (owner answer on sk-q-29490b1c04068cf4: "yes to all, with 5 as: measure here, fix elsewhere"). Write the sk-52z map body and file its research tickets. Destination: an approved spec for the Pi build-session setup (extensions and packages loaded, starting context: skills, extensions, brief; compaction; routing) with a measured before/after on build speed. Speed = median launch-to-accepted-report time on a fixed set of re-run briefs, fix rounds counted alongside. Scope: Pi as build harness only, incl. read-only test sessions; coordinators and chats out. Which harness builds use stays with sk-0kq. Test gates and lock waits: measured in the baseline, fixed elsewhere (Out of scope). A paid TypeSafe key is allowed if measured speed or quality pays for it, cost named. Everything installed is a removal candidate: the Omarchy extension and six Omarchy skills loaded into every Pi build, pi-subagents (typebox warning), the five jev packages, pi-web-search (in npm folder, not listed).
- 2026-12-19 user: [instruction 1072ddc5b8c3 acting] writing sk-52z map body and filing research tickets
- 2026-12-19 user: [instruction 1072ddc5b8c3 done] sk-52z map body written (Destination, Notes, Decisions so far, Not yet specified, Out of scope); research tickets sk-52z.1-.5 filed with wayfinder:research
- 2026-12-19 user: [instruction 2b7a47e79a0d] Owner answered sk-q-4e73e35da45c5333: start all five (sk-52z.1 to .5). The map session (skills owner-chat t2km) is running them now with research subagents; do not dispatch builds for them. Mark them in progress if your queue needs it (claim is coordinator-only). Reports land at builds/sk-52z.2..5/report.md; .1 writes the note at docket doc path note research pi-build-baseline, from existing records only: no re-runs until the owner names an account and count.
- 2026-12-19 user: [instruction 2b7a47e79a0d acting] claiming sk-52z.1-.5 for the map session t2km; no builds
- 2026-12-19 user: [instruction 2b7a47e79a0d done] sk-52z.1-.5 marked in_progress with notes naming t2km; go-state shows pickup map; no builds launched
- 2026-12-19 user: Fix-elsewhere work opened per owner answer sk-q-4792c6ab98413bd1 point 1: sk-f6d (skills gate time), sk-myi (coordinator and owner wait). docket gate.lock routed to the docket coordinator.
- 2026-12-19 user: Docket side of the gate-lock work: docket-ngi 'Shorten builds' wait on the shared gate lock' (docket Backlog).
- 2026-12-19 user: In progress as the map, worked by the map session (skills owner-chat t2km); not a dispatch build.
- 2026-12-19 user: [instruction 7a7652db97b3] All five Pi harness research reports are written; the research ran in owner-chat t2km subagents, not builds, so nothing is running for these claims. Reports: sk-52z.1 notes/2026-12-19-research-pi-build-baseline.md; sk-52z.2 builds/sk-52z.2/report.md; sk-52z.3 builds/sk-52z.3/report.md; sk-52z.4 builds/sk-52z.4/report.md; sk-52z.5 builds/sk-52z.5/report.md (all untracked in the main checkout). Please link each from its ticket, commit them, and close sk-52z.2 to .5 with their gists. Leave sk-52z.1 open until the owner answers docket question sk-q-4792c6ab98413bd1 (rescope speed work to gates and waits; re-runs or not). Side findings filed as deferred tickets: sk-o6g (tracked beads skill), sk-wd5 (check.py budget undercounts).
- 2026-12-19 user: [instruction 7a7652db97b3 acting] reading reports; branch, PR and closes next
- 2026-12-19 user: [instruction 7a7652db97b3 done] PR 211 holds the five reports (public-repo redactions: home paths, password manager, spend figure); sk-52z.1-.5 closed with gists; .1 closed too because sk-q-4792c6ab98413bd1 is already answered
