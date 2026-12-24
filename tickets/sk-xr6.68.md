---
id: sk-xr6.68
title: "launch.py round accepts the after_pick slot docket grants once a running build's design is picked"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 317: round accepts the after_pick slot for a live build"
stage: "end"
---

## For you

After you pick a design for a build that is still running, the coordinator sends its finishing round with `launch.py round`, on the slot docket grants for it. Today `round` refuses that slot and the coordinator falls back to a hand-typed `hc send` plus a recovery entry in the stage log.

**What happened**

Reported by the docket coordinator (t5cg) on 2026-12-21, twice: docket-2tn and docket-xg4.35. The build had sent its pictures, you picked on a superseding design question, docket granted `after_pick`, and `launch.py round` refused:

```
slot granted to after_pick, not fix_round; run docket slot ask <t> fix_round
```

Asking for `fix_round` instead would put the ticket back in the line behind its own grant.

**Why it fails**

In `start()` (`skills/dispatch/scripts/launch.py`), a round into a live terminal is `resuming`, and `resuming` always maps to `fix_round` (or `step_up`). The `after_pick` branch is only reached for a new terminal. A live build whose stage log is at `design` and whose loop already records the pick (`launch.py design`) is the after-pick case docket means.

**Wanted**

- `launch.py round` into a live build asks for and accepts `after_pick` when `after_pick(ticket, loop_text)` is true and the loop's Design line names an answered design question; otherwise `fix_round` as today.
- With an enforced grant (sk-xr6.34), the redeemed job must match the same choice.
- The stage log records the move from `design` to `build` as an after-pick start does today, with no hand-written recovery event.
- Leave `launch.py design`, new-terminal after-pick starts and ordinary fix rounds unchanged.

## How to check

- CLI test: a live build at `design`, Design recorded from an answered question, docket granting `after_pick`: `launch.py round <t> --from <file>` sends the round, logs `design -> build`, and asks no `fix_round`.
- Same build with docket granting `fix_round`: refused with a message naming `after_pick`.
- A live build at `build` with a `fix_round` grant: unchanged.
- The stage-log model check (`check.py`, `mutants.py`) and the seven dispatch gates pass.

## Visual change

No
