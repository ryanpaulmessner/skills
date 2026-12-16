---
id: sk-l3n
title: "Approval covers one commit: merge only the head the owner approved (docket-fq7)"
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
close_reason: "Merged in pull request 75 with the pinned command after the owner's fresh Approve at head 15f33f7. Live against docket-fq7: the headless approval was refused, the head-carrying one approved. 195 dispatch tests and the pi guard suite pass."
---

Source: docket coordinator t1fx, 2026-12-14; owner's rule: any change to a pull request asks again. docket-fq7 is built, NOT installed. Pressing Approve records the head commit shown; the approval is valid only while the pull request's head is that commit. Old approvals without a head never authorise a merge. Order: docket-fq7 installed first, then the guards.

Today's behaviour that must change: closeout.md 'Sent back' says 'Existing approval stays on record', and closeout.py approved accepts an answered accept regardless of later pushes. On 2026-12-14 pull requests 71 and 72 were merged that way after a merge-with-main push (tests rerun, no other change); under the new rule each would have needed a fresh Approve.

Build:
- closeout.py approved: read the current head (gh pr view URL --json headRefOid,state; any failure refuses), require state OPEN, require the LAST history entry of the answered confirm question to be action accept with head equal to that commit. Print the merge command with a literal --match-head-commit <sha>. A stale approval prints one line saying the owner must press Approve again on the Pull requests tab (no question filed).
- closeout.md step 6 and 'Sent back': after any push the approval no longer counts; tell the owner once with the link; merge command carries --match-head-commit. global.md: same check and flag for the covered-repo merge.
- pi/house-guard/index.ts: apply the proposed patch from /home/rpmessner/dev/utils/docket/builds/docket-fq7/report.md, section 'Proposed skills patch'; node pi/house-guard/test.ts passes (12 expected discrepancies until it lands).
- Tolerant ordering: must not be merged before docket-fq7 is installed, or must accept both record shapes only until then; decide with t1fx.
- The Claude Code merge guard (hooks/merge-approval.py) is dotfiles'.

Acceptance: tests for approved with matching head, changed head, missing head, closed pull request, failed gh read; house-guard tests; fresh-session check that after a sent-back push the coordinator asks for a fresh Approve and does not merge.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: 2026-12-14: owner approved pull request 75 (sk-q-e067b22678e104b8) while docket-fq7 is merged but NOT installed. Not merged on purpose: merged now it refuses every coordinator merge ('approval predates commit tracking'), including the three docket pull requests fq7's install depends on. That approval has no head in its history, so after fq7 installs the owner must press Approve again anyway. Check each wake: a new approval's history entry carries 'head' once fq7 is installed (or t1fx says 'docket-fq7 installed'); then ask for the fresh Approve and merge with the printed --match-head-commit command.
