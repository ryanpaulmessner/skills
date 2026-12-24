---
id: sk-m5k
title: "launch.py brief refuses every --self build under docket's coordinator loop state"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-19
close_reason: "Merged in PR 200: launch.py LIFECYCLE accepts docket's coordinator state for adopt, so brief then start hands a --self build on; earlier brief/report stay as earlier rounds. docket-6wr hand-off left to t2j6."
stage: "end"
---

## For you
A coordinator can move its own `--self` build to a Pi build with `launch.py brief` then `start`, as `launch.md` says. Today that fails under the current docket.

## Why now
docket coordinator t2j6, 2026-12-19: `launch.py brief docket-6wr --from FILLS --model anthropic/claude-opus-5-5` refuses `already attempted; inspect loop.md`. `round` refuses `coordinator change: no build brief`. docket-6wr is held until this has a supported path.

Causes found:
1. `docket doc show loop <id> --json` now reports `state: "coordinator"` for an `Author: coordinator` loop. `launch.py` `LIFECYCLE` has only `('prepared', 'adopt')`, which came from the legacy parse (no Terminal → `prepared`). So `adopt` refuses every `--self` build under the current docket.
2. docket-6wr was moved from agy to Pi Haiku by hand on 2026-12-18 (owner answer docket-q-edb89771e12e8d31). That left `brief.md` and `report.md` in `builds/docket-6wr/` but no Brief, Terminal or Harness fields, and `Author: coordinator` still in place. Even with (1) fixed, `adopt` refuses `existing report` / `existing build documents`. That Pi session (t2vk) has run out of context and finished.

## Touches
- `launch.py`: add `('coordinator', 'adopt')` to `LIFECYCLE`. Check every other event against docket's state names (`docket doc show loop` states), not only the legacy parse.
- A path for a `--self` loop that already holds a brief and report from an earlier build: for example, `adopt` keeps them as the previous round's documents and writes the next brief. Or it refuses with an exact recovery command. Pick one and say why. Never ask anyone to edit `loop.md` by hand.
- Tests: the fake docket returns `state: coordinator` for a self loop. `brief` then `start` runs. A self loop with an old brief/report follows the chosen path.
- `launch.md`: the `--self` hand-off sentence, if the path changes.

## Leaves alone
docket. Non-self builds.

## How to check
- The tests above. Then t2j6 runs `launch.py brief docket-6wr --from <fills> --model anthropic/claude-opus-5-5` and `start`, and the build starts in the existing worktree at 3a91024e.
- Gates: `python3 scripts/check.py`; `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`; `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`.

## Risk or cost
Low to medium: the launch path for self builds in every repo.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
