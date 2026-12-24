# Review: sk-xr6.88 (head b26f607, base 2666364; coordinator t5c8, 2026-12-23)

Read: ticket, brief, the round-1 blocker and my answer, reports r1–r2, the diff (closeout.py, test_closeout.py, closeout.md).

## Round 1 (a2fcbd5)
- The brief's recorded-pick gate couldn't work: the pick is recorded only after the design question exists, and the question needs the pinned URLs first. Changed mid-build to "ticket labelled `design`".
- Spec, Important (caused by my brief): the live case read PNGs from the committed HEAD. That forces mockup binaries into the product branch and PR. Sent back.

## Standards
No findings. Both build types share one PNG path; the live case adds only the label check and the untracked check.

## Spec
No findings.
- A running build may publish reviewed PNGs from `.pi/design/<ticket>/…` before the design question is filed, when each pictured ticket carries the `design` label.
- A tracked PNG is refused ("keep mockups out of the build branch"). An unlabelled ticket is refused, naming the label.
- The mockups-only round is unchanged.

## Risk
No findings. 9 design-images tests pass against a fake remote that receives exactly the reviewed bytes, and no build branch is pushed.

Findings: Standards 0/0/0, Spec 0/1 fixed/0, Risk 0/0/0. Verdict: publish.
