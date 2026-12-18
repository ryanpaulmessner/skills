---
id: sk-94t
title: "Check the catalog before commits and measure linked skill descriptions"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-04
closed: 2026-12-17
close_reason: "PR 8 merged as 35ecda241c34b1d46bfbe9a070cfcbeaac903f9c after all gates passed against main 967755d. The catalog hook and linked-skill cost count are on main. The hook is opt-in and is not enabled on this machine."
---

## For you
Catch catalog errors before a commit and make the extra description cost of locally linked work skills measurable.

## Why now
The original catalog failure is resolved. The security audit entry is present and Python 3.9 runs the gate. Main passes at about 2157 of 2500 tokens and the sk-2gg candidate at 2130. Only a sample pre-commit hook exists and the house count excludes additional work links.

## Touches
Provide a repository hook and a documented, reversible way to enable it. Run scripts/check.py against the proposed commit, preserve existing hooks, and add a separate local count for linked work descriptions. Deduplicate targets across harnesses and keep local paths and content private.

## Leaves alone
No changes to work skills, upstream sources, global Git configuration, live hooks, catalog pins or the house budget. Keep the normal gate reproducible without work links.

## How to check
In a scratch checkout test a clean commit, a staged manifest gap masked by an unstaged fix, an over-budget description and a missing source. Verify pass or rejection on Python 3.9. Test duplicate, broken and absent links with fixtures. Confirm an existing hook is preserved and the extra count does not double-count house skills.

## Risk or cost
Reading the wrong tree can miss errors. Staged checks add commit time and missing pinned sources can block commits.

## Visual change
No

## Details
Original request and history, retained for reference. The scope above reflects the current audit.

From a text audit in the work workspace (2026-12-04). Agent finding, not re-checked by the coordinator: check.py reports skills/security-audit has no catalog entry and the always-on budget is about 2594 tokens against 2500; no pre-commit hook runs it; with the default python3 (3.9) it stops on tomllib. Also count the linked work skills (verify has a 715-character description) in the budget.

## Notes
- 2026-12-17 docket: Backlog: No Go mark or approved epic after editing sk-94t
- 2026-12-17 coordinator: Cleared stale claim after confirming the builder is idle and the worktree is clean. Reviewed feat/sk-94t-catalog-hook at 830a421a08ee0c593ba8a01a6538c8dbeece5edd. All 22 tests passed. The old clone now contributes zero extras with --house-checkout. Owner publication step sk-s-c0d7e67373d4510e links the review and draft. Do not start a duplicate build.
- 2026-12-17 user: Step sk-s-c0d7e67373d4510e checked: origin branch and PR 8 (open, base main) are both at 830a421.
- 2026-12-17 user: Trial merge of PR 8 onto main ecf5a2d failed the dispatch suite (builds/sk-94t/gate-fail-1.log). PR 8 changes no dispatch file, and main's own dispatch scripts fail in the same four test modules. PR 10 fixes or removes those tests. Merge PR 10 first, then rerun the checks for PRs 8 and 9. No PR 8 change needed.
- 2026-12-17 user: [instruction 56a87cf9ab70] Owner answered sk-q-c5e7f104a124f61b: "you commit both, link staging-verify". Owner chat committed both work skills (work repo main bc9975e, local only, not pushed). Remaining for you: link the work repo's staging-verify skill into ~/.claude/skills/staging-verify and ~/.agents/skills/staging-verify, matching the existing verify and staging-ops links (plain symlinks outside link.py). Check both resolve, link.py dry run does not prune them, and the work description count from sk-94t includes it. Change nothing else.
- 2026-12-17 user: [instruction 56a87cf9ab70 seen] Read the note and confirmed the owner answer in sk-q-c5e7f104a124f61b.
- 2026-12-17 user: [instruction 56a87cf9ab70 acting] Adding the two links. Nothing else changes.
- 2026-12-17 user: [instruction 56a87cf9ab70 done] staging-verify is linked into ~/.claude/skills and ~/.agents/skills as plain symlinks to the work checkout, like verify and staging-ops. Both resolve. link.py dry run shows 0 actions, so it does not prune them. linked_cost.py went from 63 to 64 extra skills and from about 2355 to 2397 tokens. Nothing else changed.
