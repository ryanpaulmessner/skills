---
id: sk-xr6.70
title: "A saved review takes a report off unreported whatever its round number"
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
close_reason: "Merged in PR 324: any saved review newer than the report takes it off unreported"
stage: "end"
---

## For you

A build the coordinator has reviewed stops blocking the stop hook as soon as the review is saved where the close-out steps say to save it, whatever else it is waiting on (a Mac check, a slot, a question).

**What happened**

Reported by the docket coordinator (t5cg) on 2026-12-21: docket-e8q's report-r3 was reviewed, and the build waits on a Mac check by the work_mac session at 22a33d9d. go-state kept it in `unreported`, so the stop hook blocked every turn end. A plain-reason hold did not clear it. The coordinator appended a `- Reviewed:` line to loop.md by hand.

**Why it fails**

Since sk-xr6.55 (PR 310), go-state drops a report from `unreported` when `builds/<ticket>/review<N>.md` for the same round is newer than `report<N>.md`. Nothing tells a coordinator to save a review there:
- `closeout.md` step 2 doesn't say where the review goes.
- The `code-review` skill saves to `docket doc path review <id> --next`, which numbers reviews by count, not by report round. docket-e8q has no review files, so `--next` gives `review.md`, which doesn't match `report-r3.md`.

**Wanted**

- go-state: a report counts as reviewed when any `builds/<ticket>/review*.md` is newer than it (not only the same round number).
- `closeout.md` step 2: save the review with `docket doc path review <ticket> --next`, and say that a saved review newer than the report takes it off `unreported`.

## How to check

- go-state test: a build with `report-r3.md` and a newer `review.md` (no `review-r3.md`) is not in `unreported`; an older review file leaves it listed.
- Existing sk-xr6.55 tests pass unchanged, and the dispatch gates pass.

## Visual change

No
