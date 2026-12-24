# sk-fbr: Serialize builder Git calls

## What changed

`factory/workers/builder/worker.md:23` now tells builders to run Git calls in the worktree one at a time, including `git status`, and wait for `git add` to succeed before starting the standalone `git commit` call. No automatic retry or changes to house-guard, dotfiles, or Herdr. Commit: `df4258c3516d38a52d83586a57cdc32c8c5c26f9`.

## Evidence

The sk-ujc Pi transcript shows parallel Bash calls, not a completed add followed by a commit (times UTC):

| Time | Calls launched together | Result |
| --- | --- | --- |
| 18:20:50.832 | `git add` and plain `git commit` | `index.lock: File exists` |
| 18:21:29.075 | `git add … && git status --short` and plain `git commit` | The status call saw the staged file; the commit said `no changes added to commit` |
| 18:21:35.306 | `git status --short` and plain `git commit` | `index.lock: File exists` |
| 18:21:40.132 | Plain `git commit` alone | Succeeded |

A retry can hide that the first commit did not see the intended staged change. The transcript shows the overlap and result, but has no historical lock-holder PID. The third overlap also makes plain `git status` a candidate for that lock error; Git may refresh the index even for a status read. `hc --skill` does not describe a Git status poller. No background poller was needed to reproduce either symptom.

I ran the real house-guard `check()` before the Git calls in a scratch linked worktree. A clean filter pauses a real `git add` after Git opens its own lock; the probe never creates `index.lock` itself. The second case schedules commit before add starts to exercise the other ordering. In the serial case it waits for add's successful exit and checks that the committed file contains the intended contents, with no retry.

```text
Before (overlap):
lsof: p1597755, the PID of the staged git add
fatal: Unable to create '…/index.lock': File exists.
lock: 5/5 index.lock failures, 0/5 no-changes failures; 5/5 commits succeeded after add exited
no changes added to commit (use "git add" and/or "git commit -a")
too-early: 0/5 index.lock failures, 5/5 no-changes failures; 5/5 commits succeeded after add exited

After (follow the worker rule):
serial: 0/5 index.lock failures, 0/5 no-changes failures; 5/5 commits succeeded after add exited
```

A separate unpaused serial loop passed 20/20 on the first attempt. Git Trace2 attributed its index writes to the 20 adds and 20 commits, not guard reads. To rerun the deterministic comparison on this machine:

```bash
scratch=$(mktemp -d /tmp/sk-fbr-rerun.XXXXXXXX)
cp /tmp/sk-fbr.ty4Xwlab/pause.py "$scratch"
for mode in lock too-early serial; do
  node /tmp/sk-fbr.ty4Xwlab/race.mjs "$scratch" "$mode" || exit
done
```

## Review

- **Standards:** No findings. One instruction beside the existing standalone-commit rule; it does not change that rule or add a second workflow.
- **Spec:** No findings. The rule prevents both reproduced interleavings and covers the recorded `git status` overlap. House-guard and Herdr stay unchanged. The worker guidance does not enforce scheduling at runtime; no fresh model sessions were authorized to measure compliance.
- **Risk:** No findings. No code or configuration is changed. The scratch probe proves the sequencing is safe for the intended contents. It does not rule out independent index users in a live worktree.

## Separate finding for the dotfiles coordinator

`~/.claude/hooks/block-sensitive-commit.sh:81` runs `git diff HEAD` only for the `--all` path, not sk-ujc's plain commits. In a separate stat-refresh trial on Git 2.56.1, Trace2 showed `do_write_index` in 5/5 of those `diff HEAD` invocations with defaults and 5/5 with `GIT_OPTIONAL_LOCKS=0` alone. Adding `diff.autoRefreshIndex=false` brought it to 0/5. The exact change for that invocation is `GIT_OPTIONAL_LOCKS=0 git -C "$repo" -c diff.autoRefreshIndex=false diff HEAD --no-ext-diff`; keep the existing cached-diff fallback. No dotfiles change in this branch.

## Final gates

Both gates recorded exit 0 at `df4258c3516d38a52d83586a57cdc32c8c5c26f9` in `builds/sk-fbr/gates.json`:

```bash
(cd "~/dev/utils/skills" && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-fbr --gate 'python3 scripts/check.py' --gate 'node pi/house-guard/test.ts')
```

```text
check_gate sk-fbr: ok
gates fix/sk-fbr-index-lock: ok
```

`docket check` reported `valid: true` with existing ticket warnings. The branch is clean. No terminals or child sessions started. No remaining in-scope work.
