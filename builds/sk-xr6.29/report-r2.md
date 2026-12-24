# sk-xr6.29 — Phase 2: approved worktree allowlist

## What changed

`skills/dispatch/scripts/worktree_sweep.py` now lets a worktree pass the untracked-files guard when all entries match the owner-approved list. This does not override tracked changes, open loops, live terminals, or unpublished commits. The preview still lists the inspected entries by group, including groups in worktrees it would remove or move.

| Pattern | Limit |
|---|---|
| `**/__pycache__/**/*.pyc` | Regular Python bytecode under real directories. Other cache contents keep the worktree. |
| Root `.pi/**` | A real, wholly untracked Pi runtime directory. Retire's existing policy also covers deeper `.pi/` directories; the sweep does not. |
| Root `target/**` | Real, Git-ignored, wholly untracked Cargo output with a root `Cargo.toml`. The checkout's local `origin` must identify `rpmessner/docket` on GitHub; another repo named `docket` does not qualify. |

Symlinks and embedded repositories still keep worktrees. On removal, the sweep unlinks only approved non-ignored files, rechecks safety, and uses Git's normal non-forced worktree removal. A move does not discard files. The recovery guide documents these limits. `closeout.py` and `launch.py` were not changed.

## Real dry-run comparison

Ran `nice -n 19 python3 skills/dispatch/scripts/worktree_sweep.py <main-checkout>` for `~/dev/utils/skills`, `~/dev/utils/docket`, and `~/dev/dotfiles`. No real `--apply` ran. Phase 1 output is in `t6gz`; fresh Phase 2 output is in `t6jr` (exit 0).

| Checkout | Would remove, before → after | Would move, before → after | Kept, before → after | Untracked/ignored keeps, before → after |
|---|---:|---:|---:|---:|
| skills | 0 → 0 | 0 → 0 | 12 → 11 | 6 → 0 |
| docket | 5 → 10 | 1 → 2 | 105 → 103 | 70 → 9 |
| dotfiles | 3 → 19 | 0 → 0 | 19 → 4 | 16 → 0 |
| **Total** | **8 → 29** | **1 → 2** | **136 → 118** | **92 → 9** |

Matching paths across both snapshots, 21 previous untracked keeps now appear as removals: all 16 `.pi/`-only dotfiles candidates and docket's `docket-bakrecord`, `docket-buildfix`, `docket-collisioncheck`, `docket-dncclose`, and `docket-mactext`. `docket-hotfix` now appears as a move. Of the previous untracked keeps, 55 still keep for open loops, 8 for unpublished commits, and 6 for untracked files. One skills path no longer appeared. The live checkout and terminal population changed between snapshots, so the aggregate keep count is not a controlled before/after experiment. The labels on remaining keeps are inventory, not proof that every entry matches the precise allowlist.

## Verification and review

- The new removal fixture went red before implementation: the preview and apply still kept the three approved single-kind worktrees. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_worktree_sweep.py` then passed 12 real-Git tests. They cover each removal kind, preview groups, mixed files, `.pi/` tracked/symlinked/non-root cases, unexpected cache files and symlinks, embedded Git, Cargo manifest/ignore/origin and root restrictions, existing keep rules, and moving without deleting runtime.
- The first Phase 2 full gate (`t6jz`, `gate-fail-1.log`) found one stale assertion: `test_closeout.py:3619` expected root `.pi/` to trigger the untracked keep. With coordinator approval, changed only that assertion to require the open-loop keep and `.pi/` group. The retire half is unchanged. The focused `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_retire_and_sweep_distinguish_runtime_from_other_untracked_files` went red on the old assertion and passed after the change.
- **Standards:** Reviewed against `fb7df03363a56ce4b9170a3a1d6497eb190db33b`. One declared allowlist; the ordered guard table and Python 3.9 floor remain. No open Critical or Important findings. Unrelated launch and retire internals not reviewed.
- **Spec:** The owner-approved limits, fixture cases, and fresh dry-run comparison are covered. Fixed the stale cross-suite expectation above. No open Critical or Important findings. No real removals were attempted.
- **Risk:** The safety fact is that the allowlist can clear only the untracked check, and only the removal path can discard files. Proved at the real Git CLI seam: allowed-only fixtures were removed, mixed/unsafe fixtures survived, and a migration carried its files. Non-forced Git removal still checks for tracked or ordinary untracked changes. The final check is not an atomic lock against external edits to ignored files; keep the existing operator rule to sweep only while coordinators are idle. No open Critical or Important findings.

## Commits and final gate

- `755c32b` — Phase 1 inventory
- `d2e5632` — Phase 2 approved allowlist and removal tests
- `d95202f94555347381980c808dc3c873e72932da` — updated the single closeout fixture expectation

Final `closeout.py gate sk-xr6.29` terminal: `t6kg`. In order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

All seven exited 0 at `d95202f94555347381980c808dc3c873e72932da`. Terminal output: `check_gate sk-xr6.29: ok` and `gates feat/sk-xr6.29-sweep-allowlist: ok`. Receipt: `builds/sk-xr6.29/gates.json` in the main checkout. The receipt records cached tracking base `4ab2ad2f613cb61d29cd84bf83f20599a81c0fa2`; the review used the brief's base above. The worktree is clean. Terminals `t6jr`, `t6jz`, and `t6kg` have exited; no test sessions were launched. Remaining: coordinator review and publication; any real sweep is an owner operation.
