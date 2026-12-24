---
id: sk-xr6.78
title: "Publishes run one at a time have no recorded state, so queued tickets read as stalled"
type: chore
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-23
close_reason: "Merged in PR 343: serial publishes record their wait in docket holds."
stage: "end"
---

## For you

When the coordinator runs publishes one at a time to keep the desktop responsive, the tickets waiting their turn show as waiting on a publish, not as stalled or as stale holds that need attention.

**What happened**

2026-12-22, after the owner's "Stop everything" pause for load 48, the skills coordinator (t5c8) ran publishes in series from chained `hc run` terminals (`hc wait <previous>` then `closeout.py publish`). Docket has no state for "publish queued": the stop hook listed the queued tickets as stalled Go work, so the coordinator added re-scope holds naming the terminal; an hour later `go-state.py` reported those holds as `stale_holds`, and the coordinator re-recorded them by hand. Several wakes went to bookkeeping instead of work.

**Wanted**

- `closeout.py publish` gains a serial mode (for example `--after <ticket>` or a repo-level publish queue) that records the waiting publish so `docket stalled`, the stop hook and `go-state.py` account for it, and starts it when the one ahead finishes or fails.
- Or, if the gate supervisor fix (sk-xr6.72) makes parallel publishes safe again, document in `closeout.md` that publishes run in parallel and drop the need for a queue. Decide with measured load from a few parallel publishes after sk-xr6.72 merges.

## How to check

- Two publishes queued in series: neither ticket appears in `docket stalled` as stalled or in `go-state.py` `stale_holds` while waiting, and the second starts when the first ends.
- Or the measured load of three parallel publishes after sk-xr6.72 is recorded in the ticket, with the decision.

## Visual change

No

## Notes
- 2026-12-23 user: [instruction bfc04d8240ca] Owner asks why the skills tab shows Paused in docket. Cause: the unneeded fix_round grant for sk-xr6.78 keeps coming back, and you let it lapse. Each lapse pauses skills for grants (slots/pause.rs: a lapsed grant pauses the project until its coordinator next reads capacity), so other skills Go work gets no slot, and the next read re-grants the same stale ask. Please clear that ask now rather than letting it lapse, for example by redeeming it and then returning it with `docket slot launch-failed`, if that fits its contract. Do not wait for docket-nwi.53. Tell the owner if docket offers no way to drop it.
- 2026-12-23 user: [instruction bfc04d8240ca acting] Clearing the stale fix_round grant: redeem then slot launch-failed
- 2026-12-23 user: [instruction bfc04d8240ca done] Redeemed grant 214651 and returned it with slot launch-failed; docket put the ask back to waiting (place 1) and re-granted it at once. Docket has no command that drops a finishing ask; reported to the owner; docket-nwi.53 tracks it.
- 2026-12-23 user: [instruction 0d07cac50cc5] Owner: the stale fix_round grant keeps coming back, now 2 grants. Returning it with launch-failed makes it worse: lifecycle.rs sends Launching + LaunchFailed back to Waiting, which re-ranks and re-grants it. The only exit from Waiting or Granted is Left (blocked, held, Go removed or parked), which goes to NotStartable. Please put sk-xr6.78 on hold now, waiting on PR 343 (approved, clean): docket hold with --waits-on that PR URL. That drops the ask and stops the pause loop. Release the hold when you merge and close it. Do not redeem or launch-fail it again.
- 2026-12-23 user: [instruction 0d07cac50cc5 acting] Holding sk-xr6.78 on PR 343
- 2026-12-23 user: [instruction 0d07cac50cc5 done] docket hold sk-xr6.78 --waits-on PR 343; capacity --json shows no sk-xr6.78 grant or waiting ask
