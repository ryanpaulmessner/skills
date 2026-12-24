---
id: sk-xr6.38
title: "Publish records the target branch and base SHA in the loop's publish stage"
type: task
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-21
close_reason: "Merged in PR 302: the publish row records the pull, target and base"
stage: "end"
---

## For you
Docket's collision report can tell which base each build was published against, so it doesn't fall back to 'publication base unknown'.

## Why now
2026-12-20, docket coordinator, from docket-p9m.19.7, where the collision report joins each launch to its PR. closeout.py publish already writes the loop's publish stage with URL, head and time. Docket asks for two more fields in that same stage record: the PR's target branch and the base SHA at publication. They should be structured fields, not a second pull store.

## Touches
skills/dispatch/scripts/closeout.py publish: the publish stage record. skills/dispatch/scripts/loop_record.py, if the stage entry format holds named fields. Tests. Use the exact field names docket-p9m.19.7 reads. The docket coordinator will forward them when that build reports, so check the ticket notes before building.

## Leaves alone
Docket, and the pull records.

## How to check
A CLI test with real git and fake gh: after publish, the publish stage carries the target branch and the base SHA that publish merged and pushed against, under docket's field names. Records published before this change still parse. The stage-log check passes.

## Risk or cost
Small. Docket treats a missing value as 'publication base unknown'.

## Visual change
No

## Notes
- 2026-12-20 user: 2026-12-20 docket coordinator (t4d6), the fields docket-p9m.19.7 reads:
- The existing publish -> merge-approval stage row keeps "at" and "evidence". It gains an optional pull_pin object: {"pull":"https://github.com/owner/repo/pull/123","head":"<full head SHA>","target":"<base branch name>","base":"<full base SHA>"}.
- pull and head must match the row's existing "URL at SHA" evidence.
- Take the pins from the successful publication itself, never from a later head.
- Older rows without pull_pin stay valid. Docket reads their target and base as unknown.
- 2026-12-21 user: [instruction 5c157cd9d7bb] PR 302 (sk-xr6.38, head 89bee55) conflicts with main (GitHub mergeable_state dirty). The owner approved that head at 19:13Z and then sent it back for the conflicts. The window saved the send-back at 19:49:38Z with delivery "local" (no coordinator told), the same as PR 298 (docket-jh1). Please merge main into the branch, resolve the conflict and republish. The new head will need fresh approval unless docket reports approval_carried.
- 2026-12-21 user: [instruction 5c157cd9d7bb acting] conflict already resolved in merge commit 28d147a (kept both imports in test_closeout.py; 4 focused tests pass); republish repub5-38 (t5v8) is gating that head; old head 89bee55 was not merged
- 2026-12-21 user: 2026-12-21 coordinator t5c8: repub6-38 timed out at 1800s on the serial 'python3 -m unittest discover -s skills/dispatch/scripts' gate (load average ~38) after merging a base move. Its gates.json predates run_tests.py; republishing with the seven run_tests.py gates every other build now records.
- 2026-12-21 user: [instruction 5c157cd9d7bb done] PR 302 republished at 29e704650acc739827cab4122df10e8566d6b3b4: merged main 6538341 (conflict in test_closeout.py resolved in cb6041b), all seven gates passed on the merged head, GitHub reports MERGEABLE; awaiting fresh owner Approve
