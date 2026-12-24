# sk-xr6.23 — Publish overlapping changes in order

Builds still run in parallel. At close-out, compare changed non-record paths with in-flight publications and open PRs for the same base. Publish the first ready PR for shared paths and wait for it to merge or close before resolving and publishing the next. Disjoint work can publish independently. Apply the same order to conflict send-backs. A solo PR whose base moved gets a detached `regate` before merge, even when Git reports a clean merge. No CLI or docket approval changes.

Publish order moves conflict resolution before the owner sees the PR instead of trying to find a better merge order after approval. It gives each PR one reviewable head in the normal case and does not require a shared integration branch or changes to build isolation. The trade-off is a longer wait to publish when an earlier PR shares a path. A conflict resolution that changes an already published head still requires fresh approval.

## Evidence

- Run `python3 ~/dev/utils/skills/builds/sk-xr6.23/evidence/replay.py` from the build worktree. It reads the captured PR paths and docket send-backs for #241–#269 and uses `git merge-tree` on historical heads in a scratch object directory. **12 docket conflict notices, 17 observed resolution rounds, 12 projected with publish order.** The replay coalesces repeat resolutions on #246, #256 (sk-cez), #261 (sk-e7g) and #263. It counts rounds, not conflict hunks. It keeps historical main tips fixed, uses PR creation and merge timestamps as readiness and approval-order proxies, and does not invent later merges for seven still-open PRs. This is a projection on the recorded order, not a forecast of fresh approval counts or completion times.
- **sk-xr6.24 / PR #269:** The publish-order check is not a substitute for combined gates. `git merge-tree --write-tree 674cd37 e82ee38` succeeds for #268 and produces the same tree as main's `9af1564`. The score test passes at `674cd37` and fails with `KeyError: 'to'` on that combined tree. A fresh detached gate before merging would have caught it. The model fallback test passes at `9af1564` and fails at `82c2f47`; it already fails on #246's recorded sent-back head `b4eeb586`, so the replay does not support calling that failure merge-only. Required gates at publish or regate catch it. Both focused tests pass with the mandated fixture fixes on this branch.
- **Guidance pressure test:** Five fresh Pi sessions before, five after, same scenario. Holding the shared-path build and publishing the disjoint one: 5/5 both times. Regating a clean merge after the base moved: 0/5 before (every run cited the old base-move exemption), 5/5 after. Finished and stopped scratch terminals: `t3vf`, `t3vg`, `t3vh`, `t3vj`, `t3vk`, `t3vm`, `t3vn`, `t3vp`, `t3vq`, `t3vr`.

## Review notes

- **Standards — Ready.** Diff reviewed against `82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b`; the launch and sent-back pointers lead to one publish-order rule, and the prior solo base-move exemption is gone. No Critical or Important findings. No production helper to test or maintain.
- **Spec — Ready.** Publish order, reproducible drill, and one separate cherry-pick for PR #269. No docket, approval, or interface changes. No Critical or Important findings. The replay cannot verify actual past Approve counts because only live approval state was available.
- **Risk — Ready.** No persistence, wire format, API, config, or concurrency implementation changed. The procedures are advisory: they do not atomically pin the remote base to the merge or enforce publish order on another coordinator. Follow the existing head-pinned approval check; repeat the gate if the base moves. No live GitHub publication or approval exercised from the build.

## Commits and final gates

- `93e84c8` — required standalone cherry-pick of `81919a6` (PR #269).
- `f6dbac5fc96fd4e34b0530371009ab5722dddc05` — dispatch guidance and passing HEAD.

```sh
(cd "~/dev/utils/skills" && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.23 --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

`check_gate sk-xr6.23: ok`; `gates feat/sk-xr6.23-merge-order: ok`. `builds/sk-xr6.23/gates.json` records exit 0 for all three commands in that order at the passing HEAD. `docket check` returned `valid: true`, with unrelated ticket warnings. Worktree clean. No remaining build work; publication belongs to the coordinator.
