---
id: sk-k6c
title: "Retire foreman; keep its main on a protected legacy branch for the runner"
type: task
status: open
priority: 3
parent: null
blocked_by: ["docket-to0","sk-u5k"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: null
close_reason: null
---

## For you
foreman is no longer used anywhere: the repos still on its ticket verbs (ui-o-matic in wow-addons, and any form-engine worktree docs that still name it) use docket, the tickets skill and AGENTS.md files drop the foreman paths, and the foreman binary is uninstalled. The rpmessner/foreman repo is then free for the phase-2 factory runner (sk-xr6.7): its current main is kept on a protected legacy branch for history.

## Why now
Owner, 2026-12-19: "maybe we can repurpose the rpmessner foreman repo and just put the existing main on a 'legacy' branch we can protect and keep around for historical purposes, since i'm not going to be using that anymore". The repo name matches the Open Factory Spec role the runner fills.

## Touches
Standing rule from the owner, 2026-12-19: "any first move for any repo using it will be to migrate it over to docket". The AGENTS.md line "Other repos with tickets/ keep foreman's ticket verbs until cutover" and the tickets skill's legacy section change to: the first work in any repo still on foreman tickets is migrating it to docket, before anything else.
Ticket tooling in the remaining foreman repos (docket onboarding in their main checkouts), the tickets skill's legacy section, ~/dev/AGENTS.md and the wow-addons and form-engine AGENTS.md lines that route to foreman, the installed foreman binary. Last: in rpmessner/foreman, a legacy branch from the current main (288293a) with branch protection, and main left for the runner.

## Leaves alone
The runner itself (sk-xr6.7 specs it after the phase-1 bar); ticket contents and IDs in the moved repos (wow-#### and fe-### stay); the agent user and accounts.

## How to check
`rg -i foreman` across ~/dev AGENTS.md files and the skills tickets skill finds only historical mentions; `docket ready` works in ui-o-matic and its agents use docket verbs; `which foreman` finds nothing; on GitHub, rpmessner/foreman has a protected `legacy` branch at 288293a.

## Risk or cost
Medium. The owner approved onboarding every remaining foreman repo to docket (2026-12-19), so no per-repo ask. Branch protection and any force-move of main on GitHub are owner actions: shown first, never done by an agent. Don't reset main until the runner spec exists.

## Visual change
No

## Notes
- 2026-12-19 user: 2026-12-19: blocked by docket-to0 (docket stops using foreman's registry, author and lock names; cross-repo, so not a dep edge) and sk-u5k (copy the fork's spec docs before main is reused).
- 2026-12-19 user: 2026-12-19 owner renamed the old local checkout to ~/dev/utils/foreman.old (registry entry updated). ~/dev/utils/foreman is reserved for the new runner's checkout (sk-xr6.7).
