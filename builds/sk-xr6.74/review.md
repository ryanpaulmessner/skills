# Review: sk-xr6.74 (head b6d1539, base 1c66e6f; coordinator t5c8, 2026-12-22)

Read: ticket (Wanted list), brief, the fixture answer, docket-nwi.33 report Remaining work, report, the diff (launch.py, test_launch.py, test_closeout.py fixtures, launch.md, go-queue.md, SKILL.md).

## Standards
No findings. Redemption stays in the permit state table; the legacy row and `slot self` are removed rather than kept as a bypass.

## Spec
No findings. Every start, finishing turn and live `resume` send redeems `granted[].id` first; checks state, ticket, job and id; labels `docket.launch=<id>` before the start or send; starts from `admission.tip` only when present; `--self` redeems with `--self`; uncertain replies reconcile against `launching[]`; `launch-failed` only when no start occurred. Live check on this machine pending: no real grant since the code was ready.

## Risk
No findings. Old-shape grants (no top-level id) now refuse with a message naming the docket needed; docket with nwi.33 is installed here. The six fixture updates in test_closeout.py change fake docket replies only.

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/0/0. Verdict: publish; run the live check on the next grant.

Live check (2026-12-22, coordinator): sk-xr6.83 started on its real grant 169592 with the branch launch.py; capacity showed granted -> launching -> running (5 -> 6), terminal t72x labelled docket.launch=169592, no "Started without a slot grant" warning.
