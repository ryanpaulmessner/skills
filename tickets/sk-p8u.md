---
id: sk-p8u
title: "Start and relaunch every build only through launch.py, keeping its own Herdr space"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: ["sk-mav"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-18
close_reason: "Merged in PR 175: every build launch goes through launch.py in its own Herdr space; orient and recovery handle hand-started builds."
kind: feature
---

## For you
Every build, including any relaunch or harness change (Pi or agy), is started by `launch.py`. It keeps the placement `launch.py` gives it today: its own Herdr space named after the build (`herdr.space=<build name>`, folder = its worktree), which the Herdr sidebar nests under the repo. No build is started with a bare `hc run` and left without a space. Builds never become tabs in the coordinator's space.

## Why now
Owner rule relayed by docket-chat (t2hd), 2026-12-17, then corrected: the owner wants each build in its own space ("I DO NOT WANT THIS MANY TABS"). docket's coordinator relaunched 14 abandoned Pi builds in agy with a bare `hc run`. They have no `herdr.space` label, so they are invisible in Herdr (for example t2n1, docket-xg4.23). The skills coordinator also started sk-mav's agy build by hand (t2n6), because `launch.py` could only start Pi then. sk-mav adds agy launches to `launch.py`, which removes that reason.

## Touches
- `skills/dispatch/launch.md`, `recovery.md`, `models.md`: every launch, relaunch and harness change goes through `launch.py` (`go`, `restart [--model …]`, `round`, `fallback`), never a bare `hc run`. Name the own-space placement as the rule.
- `skills/dispatch/scripts/launch.py`: keep `--label herdr.space=<build name>`. Add a test that `start`, `restart` and `round` all set it.
- Recovery for a build already started by hand without a space: relaunch it through `launch.py restart` (docket's 14 agy builds, once sk-mav merges, with `--model agy:gemini-4-neon-medium`, which also installs the agy guard).
- Optionally, `go-state.py` or orient flags a live `ticket=` build terminal with no `herdr.space` label.

## Leaves alone
Own-space placement itself. Worktrees. Coordinator and chat placement.

## How to check
`start`, `restart` and `round` tests assert `herdr.space=<build name>`. The skill text names `launch.py` as the only way to start or relaunch a build. A live build without a space label is reported, if that check is added.

## Risk or cost
Low. Mostly skill text and tests.

## Visual change
No

## Notes
- 2026-12-17 user: Owner answer sk-q-2a860a5fd298f16d: hold the skill-text part (live writing-for-agents sessions) until a Pi model resets; code and tests continue. Relayed to sk-p8u, sk-81o and sk-0zu builds.
- 2026-12-17 user: Coordinator review of 95b7818..7c95052: tests only, launch.py already sets herdr.space=<build name> on every terminal launch; mutation check showed the tests fail without it. Skill text held per sk-q-2a860a5fd298f16d.
