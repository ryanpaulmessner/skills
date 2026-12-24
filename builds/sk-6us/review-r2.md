# Review: sk-6us round 2 (head bec9451, base main 818a106; coordinator t5c8, 2026-12-21)

Read: both reports, the round-2 diff stat, `worktree_sweep.py`'s rule table and fact gathering, and the real-machine dry run in `report-r2.md`. Gate receipt: seven commands, exit 0 at bec9451. Main has since moved to bc7d9a4 (PRs 307 to 309); `git merge-tree` shows no conflict.

## Standards
No Critical or Important findings. The sweep keeps its decisions in an ordered table with Git and Herdr effects outside it, and retire keeps main's lifecycle as instructed in round 1.

## Spec
No Critical or Important findings for retire. The four existing retire tests are unchanged and pass; retire adds the live-terminal and locked-registration keeps.

## Risk
**Important: the sweep removes a prepared build that is waiting for its slot.**
- The dry run in `report-r2.md` lists `would remove` for `sk-xr6.41-worker-scratch`, `sk-xr6.63-name-limit`, `sk-xr6.64-recovery-states` and `sk-zss.6-publish-review-fail-closed`, each "merged into the remote base". All four were builds `launch.py prepare` had made and that were waiting for a slot: worktree at the base commit, no terminal yet, a filled brief and a loop record. sk-xr6.63 and sk-xr6.64 were started minutes after the snapshot.
- Cause: in `worktree_sweep.py` the `merged` row (remove) comes before `recorded` (keep), and the `recorded` fact is only gathered after the merged check returns. A branch with no commits is trivially an ancestor of the base, so every prepared build is "merged".
- Removing one deletes the worktree and branch a loop record still points to, and the next `launch.py start` fails on the missing worktree.
- The same rule would remove a design round's worktree waiting for its pick if its branch has no commits yet, and any build restarted at base.

What makes it safe: a worktree named by a loop record (its `Worktree:` line, absolute or `~/`) is kept unless that build's stage log has reached `end` (retired or abandoned). That check comes before `merged`. Retire is unaffected: it removes only its own target after its pull request merged.

Declined to judge: the migration of the 90 recorded legacy worktrees (separate change, as the report says).

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/1/0. Verdict: fix round.
