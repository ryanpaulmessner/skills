---
id: sk-xr6.83
title: "Fix rounds rerun the failing test alone before asking for a full gate"
type: chore
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-23
close_reason: "Merged in PR 340: fix rounds rerun the failing test alone before the full gate."
stage: "end"
---

## For you

A fix round for a failing check reruns just that one test before it asks for a full gate, so a build that hasn't fixed it yet finds out in seconds instead of after a full gate run and a gate slot.

**What happened**

From docket-nwi.51 (gate time), raised by the docket coordinator (t5cg) on 2026-12-22: a fix-round build asked for a full `closeout.py gate` (about 10 minutes in docket, plus the wait for a gate slot) to learn whether its fix worked. Running the failing test alone went red and green in 2.5 s. Docket's report, `builds/docket-nwi.51/report.md` in the docket main checkout, section "Proposed fix-round targeted check", gives its form, for example `nice -n 19 env CARGO_BUILD_JOBS=3 RUST_TEST_THREADS=3 INSTA_UPDATE=no mise exec -- cargo test --locked -p <pkg> --test <binary> <name> -- --exact` (`--lib` for unit tests).

**Wanted**

- `closeout.md` → **checks failed** (and the fix-round brief it leads to): the round names the failing test and tells the build to run it alone first, in the repo's own form (from the failing gate log); if it fails, fix and rerun it before running the full gate. A pass still needs the full recorded gate.
- Keep the wording repo-neutral; docket's cargo form is one example.

## How to check

- Read the edited `closeout.md` section: a coordinator writing a fix round for a failed check names the failing test and its single-test command, and the build runs it before the full gate.
- `python3 scripts/check.py` passes.

## Visual change

No
