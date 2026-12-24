---
id: sk-xr6.76
title: "A resume recorded done before its hold release cannot be replayed"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-22
close_reason: "Merged in PR 331: replaying a done resume finishes its hold release"
stage: "end"
---

## For you

If the coordinator dies right after recording an owner's "resume" as done, rerunning the same command finishes the job: the stop hold is released and the ticket moves again. Today the ticket stays held with no scripted way out.

**What happens**

`instruct.py outcome <ticket> <id> done` for a resume (an ordinary instruction after a stop) writes the `done` note first (`record`), then calls `release_resumed`, which releases the `instruction:<stop id>` hold. A crash between the two leaves `done` recorded and the hold in place. Rerunning the command is refused as `illegal transition done -> done`. Reported 2026-12-22 by the foreman coordinator (t5cj) from fm-0v5.20, which implements the owner-resume row and will fail closed there until this lands.

**Wanted**

- `outcome <ticket> <id> done` on an instruction already recorded `done` is an idempotent replay: it writes no second note, and when the instruction is a resume it runs `release_resumed` so a hold still waiting on a now-unbinding stop is released. Any other status on a `done` instruction is still refused.
- The transition table in `instruct.py` gets the replay as a row, not as a special case outside it.

## How to check

- Test with a fake docket: record a resume `done`, simulate a crash before the release (hold still `instruction:<stop id>`), rerun `outcome … done`; the hold is released, the notes are unchanged, and the command exits 0.
- Rerunning on a resume whose hold is already released does nothing and exits 0.
- `seen`, `acting` or `paused` on a `done` instruction is still refused.

## Visual change

No
