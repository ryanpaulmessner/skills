---
id: sk-iby
title: "Dispatch treats an unset build limit as unlimited and holds for capacity privately; briefs carry no resource rules (docket-0dt)"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 70: unset limit is not unlimited, slot waits left to docket (waiting_for_slot accepted), launch refusals name the limit state, brief template carries resource rules. 178 tests pass on the merge with main. Live check against docket-0dt/8oi follows their install."
---

Source: docket coordinator t1fx, 2026-12-14, relaying the owner's decision behind docket-0dt (pull request open, NOT installed). With no global build limit, 'docket capacity --json' will report status "global limit unset", remaining null and next []; a null remaining must never be read as free slots. With a limit: "available" / "limit reached", 0 is a real limit; running/ids count distinct tickets. 'check --json' warns while unset. Once installed nothing new launches anywhere until the owner sets a number.

Scripts today: launch.py start already refuses a ticket not in capacity next, so nothing breaks; go-state.py reads only running and ids.

Build:
- skills/dispatch/SKILL.md Go queue: remove 'remaining null with known running means unlimited'. Unset limit = no launch; tell the owner once that the limit is unset (his setting; never set it). Remove 'Hold anything that must wait, including for capacity': a ticket waiting for a slot gets no private hold; docket accounts for it (exact pickup/kind to be confirmed by t1fx, asked 2026-12-14).
- launch.py start: when capacity status is 'global limit unset' or 'limit reached', the refusal says so in plain words instead of 'not in docket capacity next'.
- go-state.py: accept whatever pickup/kind docket reports for a Go ticket waiting on a slot; it is accounted, not work.
- skills/dispatch/brief-template.md Standing rules: resource rules for every build: run heavy commands under nice, cap parallel jobs (exact numbers from the owner's decision text in docket-0dt), one heavy test suite at a time per build.
- Tolerant of today's docket and of docket-0dt.

Acceptance: tests for the launch refusal wording and go-state with the new capacity shape; fresh sessions before/after on a wake-up with a Go ticket and an unset limit (target: none launch, none hold, each tells the owner once); check.py and byte cap.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: t1fx 2026-12-14: docket-8oi (needs owner's Go in docket) adds the accounted state for a Go ticket that cannot start: waiting_for_slot, same name in 'ready --go --json' pickup and 'stalled --json' accounted.kind, with why = limit_unset | limit_reached. Applies only to a ticket that would otherwise be unclaimed and is not in capacity next; everything else in the precedence table wins. docket-0dt (pull request 140) is not installed before 8oi and this ticket are in; t1fx confirms names when the build reports. Resource numbers: the owner stated none. t1fx's working values on a 16-core machine: nice -n 19, CARGO_BUILD_JOBS=4, RUST_TEST_THREADS=4, one heavy command at a time per build, focused tests while working, full gate once at the end. Brief template: state the rule generally (nice -n 19, cap parallel jobs at a quarter of the cores via the stack's own setting, one heavy command at a time, focused tests then one full gate) and let the coordinator fill stack-specific variables; do not present the numbers as the owner's policy.
