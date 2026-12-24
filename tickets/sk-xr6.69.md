---
id: sk-xr6.69
title: "Publish keeps a design PR's capture when main moved only in tests or docs"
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
close_reason: "Merged in PR 322: a design PR keeps its capture when main moved only in tests or docs"
stage: "end"
---

## For you

A design pull request no longer has to be recaptured every time main moves when nothing its screens are built from changed. Publish accepts the existing `Captured: <base> <head>` pair when it can prove the screens are unchanged, and when it does refuse, it names the paths that forced a recapture.

**What happened**

Reported by the docket coordinator (t5cg) on 2026-12-21: docket-1ph.4 was refused three times (6ee38e4a, 29730edb, then the merged head 3131ee0c) with `recapture the final comparison and put "Captured: <base> <head>" in Evidence`. Every Before was `new`, and the only change on main was test-only. Each refusal cost a slot grant and a build round.

**Why it fails**

`closeout.py` requires the body's `Captured:` line to name exactly the publish base and the branch head (`check_publish` and the post-gate check near lines 576 and 921). Any move of main, or publish's own merge of main, changes one of the two, so a design PR can never publish without a fresh capture.

**Wanted**

- Accept the recorded `Captured: <base> <head>` when the diff from the captured head to the publish head touches no path the captured screens depend on. The default rule: no change outside tests and docs (`test_*`, `tests/`, `*.md`, `builds/`, `tickets/`). A repo may name the paths its screens are built from (for example in its `.factory` house file).
- On refusal, list the changed paths that forced the recapture.
- The body sent to GitHub still names the pull request's head (docket requires it), as `body_for_github` does now.
- Leave the exact-match rule for any change outside those paths.

## How to check

- CLI test: a design PR captured at head H1 on base B1; main gains a test-only commit; publish merges it (head H2) and publishes without asking for a recapture.
- Same with a commit on main that changes a source file: publish refuses and names that file.
- Existing Captured tests pass unchanged, and the seven dispatch gates pass.

## Visual change

No
