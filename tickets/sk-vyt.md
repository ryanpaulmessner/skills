---
id: sk-vyt
title: "Merge check reads docket's single approval record (docket pull show URL --json) instead of the approval question"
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
close_reason: "Merged in pull request 83 (merge 4340325, pinned to c420821 under the old check); activated by sync on the docket coordinator's word; their live comparison: 12 record cases 0 mismatches, 137 command checks 0 discrepancies. Not yet exercised: a real allow on an open pull request with a new-style Approve."
---

From docket coordinator t1fx, 2026-12-14; docket's cutover build docket-of9 (Approve writes the one v1 record). Contract: /home/rpmessner/dev/utils/docket-approvalcutover/docs/specs/pull-approval.md, section 'Contract for the guards' (docket worktree, read only; not merged yet).

In short: run the installed 'docket pull show URL --json' in the uniquely resolved configured checkout. The ONLY allow is exit 0 with exactly one JSON object of exactly five keys {version:1, pull:<exact canonical URL>, head:<40 lowercase hex equal to the single literal --match-head-commit>, approved:true, reason:'owner_approved'}. Everything else refuses: approved:false, non-zero exit, the old nested verdict shape, malformed output, timeout, empty stderr. No fallback to questions, notices or legacy receipts. Watch-only repos stay refused until both guards pass identical exact-version tests. Only an immediate server-pinned merge.

Build (skills side): closeout.py 'approved' (and the records-PR manual check in closeout.md, global.md and any other reader of the approval question) switch to this record; --approved-in-chat behaviour for repos outside docket config decided against the spec; tests with fixtures for every refusal above; take part in docket's extended verify-merge comparison (zero mismatches). pi/house-guard only if it reads approvals (check).

Install order (t1fx's proposal, to be confirmed by the docket-of9 report before anyone acts): (1) docket-of9, dotfiles dot-kqg and this ticket's pull request are all built and held; (2) the owner approves all three while docket still writes question records; (3) docket-of9 merges and is installed, docket merges pause; (4) dotfiles and skills merge their pull requests under the old check using the step 2 approvals, heads unchanged; (5) verify-merge comparison, then merges resume. A head that changes after step 3 cannot be re-approved for the old check (recovery: previous docket binary, approve, repeat from 3). So: after the owner's Approve, do NOT push to this pull request, and do NOT merge it until t1fx says docket-of9 is installed.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: Build question answered by coordinator 2026-12-14: retire after merge verifies MERGED + branch/base + ancestry and reads no approval (spec requires OPEN, so a merged pull request always answers approved:false). pi/house-guard/test.ts:443 simulates a hook reading question history: out of scope, ticket with the dotfiles hook change (dot-kqg).
- 2026-12-14 user: Cutover order refined by t1fx 2026-12-14: (1) all three pull requests built and held; (2) owner approves all three; (3) merge all three under the old checks BEFORE installing anything; skills: merge on GitHub and do NOT run sync-main (the sync is the activation, since ~/.claude/skills/dispatch links into the main checkout); close out nothing else in this repo between merge and sync; (4) merges paused, docket installed, then on t1fx's word run sync-main.py . ; (5) comparison, zero mismatches, merges resume.
- 2026-12-14 user: Owner approved pull request 83 at head c420821da9171f559c0a989846a2066264d7acb1 (sk-q-468515489a05c25f, 2026-12-15T03:11Z). Deliberately NOT merged: waits for the docket coordinator's call for step 3 (all three merge under the old checks), then sync-main only on their word in step 4. Do not push to the branch.
- 2026-12-14 user: Cutover step 3 done 2026-12-14: pull request 83 MERGED 4340325c75250b5aea8beee2d6727380426d8bf1, pinned to c420821 under the old check. Main checkout NOT synced on purpose; run 'python3 skills/dispatch/scripts/sync-main.py .' only on t1fx's ACTIVATE, then retire sk-vyt and release sk-by5.
- 2026-12-14 user: Cutover step 4b 2026-12-14: synced main to 4340325 on t1fx's ACTIVATE; new check live. Probe on merged pull request 83: docket answered approved false / reason closed, closeout.py approved --pull refused with exit 2. Not yet seen live: an open pull request with no record, and an allow. Retire after t1fx's RESUME.
