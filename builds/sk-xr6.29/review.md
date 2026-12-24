# Review: sk-xr6.29 (head d95202f, base main fb7df03; coordinator t5c8, 2026-12-22)

Read: the ticket, brief, my Phase 1 acceptance, the owner's answer on sk-q-8615b0f093b9a0e6 ("All three: __pycache__, root .pi/, docket's target/"), round 2, my two scope answers (docket identified by origin; one stale `test_closeout.py` assertion), report and report-r2, and `git diff fb7df03 d95202f`.

## Standards
No findings. One declared `DISPOSABLE` table with a reason per pattern; the ordered keep rules are unchanged and the allowlist only clears the `untracked` fact.

## Spec
No findings.
- `**/__pycache__/**/*.pyc` regular files under real directories; root `.pi/**` only when wholly untracked and a real directory; root `target/**` only when ignored, wholly untracked, next to a regular `Cargo.toml`, and the checkout's local `origin` is the docket GitHub repo. Symlinks, embedded repositories (opaque `dir/` entries), nested `.pi/` and anything else keep the worktree.
- The dry run still lists groups, also for worktrees it would remove or move.
- The one `test_closeout.py` change is the sweep assertion I approved: the fixture is now kept for its open loop, with the `.pi/` group listed; the retire half is unchanged.
- Real dry runs (no apply): removals 8 → 29, untracked keeps 92 → 9 across skills, docket and dotfiles; the 21 new removals are named in report-r2.

## Risk
- Deletion happens only on `--apply` for a worktree already eligible for removal: `discard_unignored_files` opens each parent with `O_NOFOLLOW|O_DIRECTORY`, re-checks the entry is a regular file and unlinks it; ignored files go with Git's non-forced `git worktree remove`, which still refuses tracked or other untracked changes. A move never discards files.
- `.pi/` in a removed worktree can hold that build's Pi session and design evidence; the owner chose that knowingly.

Declined to judge: none.

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/0/0. Verdict: publish.
