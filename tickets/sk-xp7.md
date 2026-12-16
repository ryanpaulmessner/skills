---
id: sk-xp7
title: "pi/house-guard/test.ts simulates the old approval read (question history) in a test hook"
type: chore
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 85 at head d87056e: pi guard merge tests read a fake docket pull show record; 26 stale checks fixed, 336 ok."
---

Left out of sk-vyt on purpose. pi/house-guard/test.ts around line 443 builds a simulated shell hook that compares questions.json final history head to 'gh pr view'. Not production, but it now models a check that no longer exists (dotfiles dot-kqg switched the real hook to 'docket pull show URL --json', five-key verdict). Update the simulation to the new record so the test describes the live behaviour, or delete it if the real hook's own tests cover it.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: Scope is larger than filed (found 2026-12-14 after the cutover): 'node pi/house-guard/test.ts' on main now FAILS 26 checks (306 ok). The merge section (around lines 395-460) feeds the installed dotfiles hook question fixtures (questions.json, live.json), but the live hook now reads 'docket pull show URL --json'. The guard itself still blocks; the tests are stale. This test is the gate for every guard change, so it must be fixed before the next one.
