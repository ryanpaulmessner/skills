# sk-6us — protect prepared worktrees

## Changed

The repo-wide sweep now keeps a worktree named by an open `loop.md`, even if its branch tip is already on the remote base. It reads the current stage with the existing `loop_record` parser and expands both absolute and `~/` paths. Missing or unreadable stage history does not prove `end`. The check applies to removal, migration, and pruning of missing registrations; the sweep reloads loop records before acting. Ended worktrees still need to meet the existing cleanup checks. Migration continues to leave recorded paths alone. Targeted retire is unchanged in this round.

- `181b74743efbf7f141065608268d5eb6123dd2b9` — merged local main `bc7d9a4` and fixed the review finding.
- `2be8aa0cf959df81e4bbb102ffbd9833e59f6525` — registered and verified the sweep's isolated Python startup; final passing HEAD and clean worktree. Did not merge the later tip `c9f75b8`; the gate receipt reports it as the cached remote base, not as a parent of the tested commit.

## Evidence and review

- **Standards:** reused the loop reader rather than defining another stage format. The new guard is in the ordered decision table; Git and Herdr remain outside it. The first gate attempt flagged the new `loop_record` importer (`gate-fail-3.log`); `2be8aa0` adds sweep startup coverage under `python -I` and fixes the failure. Reviewed against brief base `e6353dda7bd8b56022fedb915a328ed4284c3179`, separating upstream changes from the fix with `bec9451..HEAD` on the touched files.
- **Spec:** the CLI regression first failed for absolute and home-relative paths because both appeared as `would remove`. It now verifies preview and apply both keep `prepare`, a damaged log still keeps the tree, and a valid `end` allows removal of the same clean merged tree and its branch. A second fixture checks that a missing registration is not pruned while its loop is open. The 11 focused sweep, legacy launch/recovery and retire tests passed; the 9 focused sweep/import tests passed after the isolated startup fix.
- **Risk:** tested with real throwaway Git repos (proof level 4) that a branch at base cannot make an open worktree eligible. The real-machine dry run shows the two still-idle worktrees from the review kept by their open records; the other two now have live terminals and are kept for that reason. The sweep relies on the latest persisted stage. An interrupted re-prepare that replaced loop fields but left only an older build's `end` was not exercised; distinguishing generations across that window would require launch/record changes. Review a fresh dry run before any apply. No real remove or move ran. Migration of named worktrees remains out of scope.

## Final gate

From `~/dev/utils/skills`, on Herdr terminal `t61g`:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-6us \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

`check_gate sk-6us: ok`; `gates feat/sk-6us-worktrees: ok`. All seven exit codes are `0` in `builds/sk-6us/gates.json` for `2be8aa0cf959df81e4bbb102ffbd9833e59f6525`. Gate terminals `t612` and `t61g` both exited. No child agents or previews were started.

## Machine dry run

Read-only snapshot: `python3 skills/dispatch/scripts/worktree_sweep.py <main-checkout>`. Every proposed removal and move is listed below, along with the four worktrees from the review. Totals: 8 proposed removals, 1 proposed move, 132 kept.

```text
=== ~/dev/utils/skills ===
kept ~/dev/utils/sk-xr6.41-worker-scratch: named by an open loop record
kept ~/dev/utils/sk-xr6.63-name-limit: live Herdr terminal t606
kept ~/dev/utils/sk-xr6.64-recovery-states: live Herdr terminal t60k
kept ~/dev/utils/sk-zss.6-publish-review-fail-closed: named by an open loop record
Summary: remove=0 move=0 keep=21

=== ~/dev/utils/docket ===
would move ~/dev/utils/docket-assets -> ~/dev/utils/docket-worktrees/docket-assets: unmerged, on a remote branch, clean and idle
would remove ~/dev/utils/docket-macoff: merged into the remote base
would remove ~/dev/utils/docket-mainagain: merged into the remote base
would remove ~/dev/utils/docket-mainsetting: merged into the remote base
would remove ~/dev/utils/docket-readme4bo: merged into the remote base
would remove ~/dev/utils/docket-readme8i6: merged into the remote base
Summary: remove=5 move=1 keep=93

=== ~/dev/dotfiles ===
would remove ~/dev/dotfiles-devserve: merged into the remote base
would remove ~/dev/dotfiles-hook: merged into the remote base
would remove ~/dev/dotfiles-readme: merged into the remote base
Summary: remove=3 move=0 keep=18
```
