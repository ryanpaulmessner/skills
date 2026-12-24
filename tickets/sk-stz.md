---
id: sk-stz
title: "coordinator-start treats a labeled bare shell as a live coordinator"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "PR #162 merged at 9cf0251; coordinator-start treats coordinator and owner-chat tabs left as bare shells as stale, closes idle ones and resumes their session."
---

## For you
After a restart, Herdr restores coordinator terminals (docket t1fx, skills t75, dotfiles t16s) as plain zsh that keep role=coordinator. Docket correctly sees no reachable coordinator and offers Start coordinator, but coordinator-start existing() counts any live labeled terminal, prints "already running at tX", focuses the shell tab and launches nothing.

Fix: in existing(), a live role=coordinator terminal whose foreground is not an agent is stale. Drop its role label and recover in a new terminal, resuming its session label (t1fx keeps session=77546495-...) as the hang-up path already does. Match docket-core coordinator.rs reachability (t.agent().is_ok()).

## How to check
With a labeled bare-zsh coordinator tab, click Start coordinator in docket: a new coordinator terminal starts and resumes the old session; docket coordinator no longer warns "cannot receive notices".

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 user: Owner report 2026-12-17 20:2xZ: clicking the skills pair button printed 'skills-chat: already running at t2fx' into a bare-zsh role=owner-chat terminal and launched nothing. Same root cause in existing(); scope question filed.
- 2026-12-17 docket-chat: Instruction (owner asked in docket-chat t2hd, coordinators were down): fix built and committed as eed9df5 on branch fix/sk-stz-stale-coordinator in worktree ~/dev/utils/skills-sk-stz. Coordinator: push that branch and open the PR with body builds/sk-stz/pr.md. Verified live: this branch's coordinator-start recovered docket (t1fx -> t2j6, resumed session), skills (t75 -> t2j7) and dotfiles (t16s -> t2j8). Suites pass on 3.14; 3.9 not run (not installed).
- 2026-12-17 user: Coordinator t2j7: eed9df5 is not pushed alone. Ryan picked (sk-q-17a92bb7a92bc9a0) Neon plus the owner-chat case in this fix, so build t2j9 fast-forwards fix/sk-stz-bare-shell to eed9df5 and adds owner-chat on top; one PR from that branch after review and gates (including Python 3.9). Worktree ~/dev/utils/skills-sk-stz is left untouched.
- 2026-12-17 user: Owner accepted sk-q-eb845ff012cdf920: coordinator removed role=owner-chat from bare zsh t2fx (skills / chat tab; terminal left running, session label kept) so the skills button can start a new chat before the fix merges.
