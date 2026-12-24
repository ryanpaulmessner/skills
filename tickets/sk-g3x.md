---
id: sk-g3x
title: "Finish the skills adoption on the owner's second machine so the coordinator launcher exists there"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-16
close_reason: "Owner ran the run sheets on his second machine (steps sk-s-caa4ccc6356fcbe4, sk-s-7dcb6540293021b7, sk-s-f44fd557af46aca6): link.py --apply made 128 actions and ~/.claude/skills/dispatch/scripts/coordinator-start exists and prints its usage. Not done there: check.py still reports the missing cloudflare source folder (message improvement filed as sk-8jl), the house-guard tests were not run (pi is not installed there), and the merge worktree is 192 commits ahead of his fork, unpushed. No agent ran anything on that machine."
---

## For you
A coordinator can be started on your second machine from docket (the far-coordinator trial, docket-4bo.13), because the house skills there are the merged fork-plus-upstream set with the launcher linked in.

## Why now
Owner decision docket-q-5ad5ba76b726d65e, 2026-12-14: 'Finish the adoption there'. The trial was refused because that machine has no ~/.claude/skills/dispatch/scripts/coordinator-start. docket-4bo.13 waits on this ticket.

## Touches
On the second machine only (reachable as Herdr machine work_mac), as read by t1fx without changing anything: the skills checkout is on a local adoption branch with one untracked folder; its remotes are origin (a fork whose main lacks the launcher) and upstream (this repo); a worktree on an upstream-merge adoption branch is clean, pushed to that origin, level with upstream main, and contains the launcher; a link.py dry run from it would relink about 69 skills into ~/.claude/skills.
Steps to settle with the owner before acting: which checkout the links should point at (the merge worktree, or the main checkout moved to the merged branch); what happens to the local adoption branch and its untracked folder (kept as is); then link.py dry run, read it, link.py --apply; check the launcher path exists; run the guard tests and the live probe there (Python version, shfmt, pi); headless launcher smoke test.

## Leaves alone
The fork's main and its history. The local adoption branch and the untracked folder: nothing is reset, deleted or force-moved. No work repository names or host names in any tracked file here.

## How to check
- On that machine: ls ~/.claude/skills/dispatch/scripts/coordinator-start exists and resolves into the chosen checkout; python3 scripts/check.py passes; node pi/house-guard/test.ts and python3 pi/house-guard/live.py pass or each failure is ticketed here.
- t1fx reruns the far-coordinator trial and it starts.

## Risk or cost
Relinking about 69 skills changes what every agent session on that machine loads; a wrong link target could strand sessions on a half-merged set. This is someone else's working machine state: every step that changes it is confirmed with the owner first.

## Visual change
No

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-15 user: Owner's answer 2026-12-15 (sk-q-342dcef23c7e826e): 'don't do any more work on the work_mac, just let me drive it out from that machine'. No agent changes anything there. What was read, for whoever does it on that machine: from ~/dev/skills-worktrees/adopt-upstream, 'python3 scripts/link.py' (dry run) lists 128 actions: 126 relinks from ~/dev/utils/skills to the merge worktree in ~/.claude/skills and ~/.agents/skills, 2 new links (tickets), nothing removed; '--apply' makes them. The merge branch is 115 commits behind this repo's main (fetched 2026-12-15); python3 there is 3.9.6 and the board scripts need 3.11 until sk-e4y merges; pi is not installed there. The only change made by an agent was one 'git fetch upstream' in the merge worktree.
- 2026-12-16 user: Step sk-s-caa4ccc6356fcbe4 done 2026-12-16 with result: check.py fails there on "source path missing for cloudflare:skills/security-audit". Cause: the catalog source [sources.cloudflare] expects a clone at ~/dev/utils/skill-sources/cloudflare-security-audit, which that machine does not have. It does not affect linking (the skill is a vendored copy in this repo). The result did not say whether link.py --apply ran or which Python a coordinator gets, so a second short run sheet asks for those.
- 2026-12-16 user: Step sk-s-7dcb6540293021b7 done 2026-12-16: ~/.claude/skills/dispatch on that machine still shows the old skill (SKILL.md 24k dated 7 Dec, scripts from 16 Nov, no coordinator-start), so the links still point at the old main checkout: link.py --apply has not run in the merge worktree. Third run sheet is one pasted line that applies the links and shows the launcher.
