---
id: sk-nda.13
title: "closeout.py: fix-round and second-change documents work (report-rN.md, pr-rN.md), and the merge step writes a message commit hooks accept"
type: bug
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 51. Live in dotfiles (coordinator t16s, 2026-12-14): publish on a fix-round build (dot-6el.21, report-r2.md, dotfiles pull request 64); the script's own merge passed the conventional-commit hook (dot-6el.22, pull request 65); retire on a report-r2 loop (dot-v1l) removed terminal, worktree and branch and closed the ticket."
---

## Incident
2026-12-14, reported by the dotfiles coordinator (t16s) from real close-outs:
1. publish and retire refuse a loop record whose Report is report-rN.md ('unexpected report path'). For a round-2 loop, publish demands pr-r2.md, which 'docket check' then rejects as 'not a document layout path'. Worked around by copying the latest report to report.md and publishing one build by hand. The round-suffixed pr and loop names came in with sk-nda.8 ('launch uses the report round for those names too'); docket's own 'doc path --next' returns a suffixed report but unsuffixed loop.md and pr.md.
2. publish's merge step uses git's default merge message. In dotfiles that fails the conventional-commit hook, so every publish that needs the default branch merged stops at 'Not committing merge' and is finished by hand.

## Build
- Use only document names docket accepts: ask 'docket doc path <kind> <ticket> [--next]' for every path and never invent a suffix; where docket has no round form for a kind, decide with a probe what a second change does (overwrite with history in git, or a docket change requested from its coordinator) and report the choice before building it.
- Accept report-rN.md wherever a report path is validated; publish copies the round's report.
- Merge with an explicit message in conventional form, e.g. 'chore(<ticket>): merge <default branch> into <branch>'.

## Acceptance
- [ ] Tests, failing first: a round-2 loop written by launch.py publishes and retires; 'docket check' (real docket in a scratch repo, not a fake) accepts every file the commands write; the merge commit's subject matches the conventional pattern
- [ ] The dotfiles coordinator closes out one fix-round build with it

## Notes
- 2026-12-13 user: From the docket coordinator (t1), 2026-12-14, his reading not a decision: report is the only per-round document; loop and pr are one per ticket (loop a running log, pr the one body, rewritten in place), so pr-r2.md being rejected looks intended. Build to that: loop.md and pr.md unsuffixed, history in git; only the report takes -rN. Also add to scope until docket-bgn lands: launch.py start requires the ticket's pickup to be 'unclaimed' in 'docket ready --go --json' as well as being in capacity's next, because next currently lists held tickets (docket-bgn).
- 2026-12-13 user: docket-bgn is fixed and awaiting the owner (t1, 2026-12-14): after it merges, capacity 'next' holds only unclaimed approved work. The launch.py pickup check built here then duplicates docket; keep it (it costs one read and fails safe) unless it ever disagrees with docket.
- 2026-12-13 user: Dotfiles coordinator (t16s), 2026-12-14: publish worked on a real fix-round build (dot-6el.21, Report = report-r2.md, dotfiles pull request 64) and on dot-6el.22 (pull request 65) where the script's own merge of master passed the conventional-commit hook. Retire with a report-rN loop not yet exercised there; close this ticket when t16s reports it.
