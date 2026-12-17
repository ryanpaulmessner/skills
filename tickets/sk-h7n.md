---
id: sk-h7n
title: "Publish, merge check, sync and retire work in a repo whose work lands on an integration branch, not the default branch"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 101; 258 dispatch tests pass on the combined tree and check.py is clean."
---

## For you
In a repo like docket, where pull requests go into an integration branch and main only receives batches, the coordinator can publish, check approval, sync and retire with the house tools instead of doing each by hand.

## Why now
Docket coordinator t1fx, 2026-12-15, found during the proof sk-2ig: 'closeout.py publish' takes its base from the repo's default branch. It asked for 'Captured: <main sha> <head>', would have merged main into the build and opened the pull request against main. Docket's work lands on feat/docket-dnc.37.3-split-desk, so every docket pull request this session was opened by hand and the publish gate, including the design checks, has never run there. docket-u7y (pull 196) and docket-4bo.15 were published by hand for this reason. Confirmed in the code: closeout.py sets the base once from sync-main's default_branch() and uses it for publish, the existing-PR check, the approved check ('PR targets a different base'), retire ('need a MERGED pull request for BRANCH into BASE', tip merged into HEAD) and records; sync-main.py and the design-round history check use the default branch too.

## Touches
- Where the base comes from: one explicit per-repo setting, read in one place. Decide with t1fx: a field in docket's repo config that docket prints as JSON (preferred: docket already knows the repo's work branch for its Pull requests screen), or a line in the repo's AGENTS-adjacent config. Not inferred from whatever branch the main checkout happens to be on.
- skills/dispatch/scripts/sync-main.py default_branch() and its callers in closeout.py (publish, approved, retire, records) and launch.py (the default-branch refusal must refuse both the default branch and the work branch as a build branch)
- the design-round history check ('HEAD' as protected history) and 'prepare a fresh throwaway branch from main' wording in launch.md
- tests with real git: a repo whose work branch differs from origin's default

## Leaves alone
Repos with no setting: behaviour is exactly as today. Never push the default branch or the work branch. The approval record check itself.

## How to check
- Tests, failing first: with the setting, publish merges the work branch, opens the pull request against it and captures against it; approved and retire accept a pull request into it and refuse one into main; sync updates the main checkout on the work branch; without the setting every existing test is unchanged.
- Then the real one: t1fx publishes the next docket build with closeout.py and reports.

## Risk or cost
The base is what every refusal compares against. A wrong or stale setting would open pull requests against the wrong branch or let retire accept the wrong merge; refuse when the setting names a branch origin does not have.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: Facts from t1fx 2026-12-15: (a) docket has no work-branch setting; it only reads each open pull request's base from GitHub. config.toml holds the repo list and build limits (owner's file: agents never edit it). (b) docket's main checkout stays on main with ticket files edited there; a separate worktree (../docket-split) tracks the integration branch and is what gets installed. (c) the integration branch is per epic, changed a few times a year at epic start; dotfiles and skills use main, so the default stays the default branch. Consequences for the design: retire and the design-round check must compare against origin/<work branch>, never the main checkout's HEAD; sync-main must leave a main checkout on main alone and update (or name) the worktree that tracks the work branch; records pull requests (ticket files live on main) may still target main, so 'records' needs its own answer. Proposed shape, coordinator's recommendation: the setting is a tracked file in the repo, changed by pull request so the owner approves it on the Pull requests screen like any change, and printed by one docket JSON read (per repo: work_branch, defaulting to the default branch). Not in the owner's config.toml, which agents may not edit.
- 2026-12-15 user: t1fx 2026-12-15: docket half filed as docket-9fj (Backlog, owner's Go): tracked work-branch setting changed by pull request, one JSON read with work_branch and default_branch, refusal when origin lacks the branch; exact command and field to come before it ships. This ticket waits on that read. Records pull requests target the work branch, the same as code (docket's ticket and build records already travel in feature pull requests to the integration branch; main receives them with the batch).
- 2026-12-15 user: t1fx 2026-12-15, the read docket-9fj will ship: 'docket branch --json' run in a checkout prints {"work_branch":"...","default_branch":"..."}; work_branch falls back to the default branch when docket.toml has no work_branch; non-zero with a clear sentence when origin, the default branch or the named work branch is missing from the cached origin refs; it never fetches. So the skills side fetches origin itself before trusting it where freshness matters (publish, retire), and an older docket without the command means: behave as today.
- 2026-12-15 user: t1fx 2026-12-15: docket-9fj (docket pull 200, not installed) matches the expected contract; refusals and old docket both exit 2, told apart by the stderr prefix as built. One difference: the setting is read from the docket.toml of the checkout the command runs in, and docket's main checkout is on main, whose docket.toml lacks work_branch until the batch lands. Options: (a) run the read in the build's or integration worktree; (b) put the setting on main by its own small pull request at each epic start. Coordinator's position: (b). The main checkout is where every coordinator command runs and is the one place a build cannot edit; under (a) a build could change docket.toml on its own branch and retarget its own pull request, and retire and sync have no worktree to ask. sk-h7n as built reads the main checkout, so (b) needs no change here. The owner decides (t1fx is raising it).
- 2026-12-15 user: t1fx 2026-12-15: asked the owner on docket-9fj where the setting lives: on main read from origin's default branch (t1fx's recommendation), on main read from the checkout, or kept off main. Do not publish sk-h7n until his answer is relayed. The first two need no change here; 'kept off main' means a redesign.
- 2026-12-15 user: 2026-12-15: main (pulls 98-100) merged into the branch at 167d7fa; two conflicts resolved (launch.py start keeps check_branch before the round tree check; closeout.md). 255 tests pass. Docket pull 200 (docket branch, reads the checkout's docket.toml) is merged to docket's integration branch as built; owner's answer on where the setting lives still open.
- 2026-12-15 user: 2026-12-15: owner answered docket-q-69a0827548d3c3fe: 'On main, read from GitHub's copy of main'. JSON shape unchanged; docket follow-up not built yet. No change needed here; publishing.
