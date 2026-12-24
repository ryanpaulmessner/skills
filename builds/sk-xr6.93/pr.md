## Summary

Builds can now run in the Codex CLI, picked with `codex:<model>` like any other model, under the house guard and without a permission bypass. You asked for this on 2026-12-23, so builds aren't stuck when Pi, agy and Claude Code all run out. It follows the shape sk-xr6.92 set for Claude Code.

```diff
 model spec            harness
 provider/model        pi
 agy:<model>           agy
 claude:<model>        claude
+codex:<model>         codex

+launch: codex [-c hooks.PreToolUse=<house hook>] [-c hooks.state=<trusted hash>]
+        [-c projects=<build worktree> trusted]   # build worktrees only, never a main checkout
+        --model M --sandbox workspace-write --ask-for-approval never --cd <tree>
+  refused unless Codex reports the house hook "trusted"
+resume: codex … resume <session-id> [continuation]
+pi/house-guard/codex-hook.py: Bash -> the house shell guards; apply_patch -> docket-owner.py per path
 factory fallback list: unchanged (Codex order waits on sk-0kq.4)
```

Tickets: sk-xr6.93

## Evidence

- **Tests:**
  - Start, restart, resume with a continuation, a fix round and a factory worker each build the expected `codex` command with the guard.
  - A launch is refused when Codex lists no house hook or doesn't trust it.
  - Session lookup works.
  - The real shell guard refuses `rm -rf` and passes `git status`.
  - A worker in the main checkout gets no trust override.
  - `-k agy` and `-k claude` still pass.
- **Live probe:** in a scratch worktree, with no prompt sent, `codex` started with this argv. `/hooks` showed the house hook from session flags, matcher `^(Bash|apply_patch)$`, Trusted. No folder-trust prompt appeared.
- **Not shown live:** a blocked file edit, which needs a model turn. You chose to merge without the one-turn probe and check on the first real Codex build (sk-q-6e41da8b1bd81dc6). A patch with no recognised paths is refused, so a wrong guess stalls the build; it can't get past the guard.
- **Review:** in round 1 a worker in the main checkout got a trust override. Round 2 limits it to build worktrees, as with Claude Code.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, the merge-approval check, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:**
- Only builds started with `codex:<model>`. No default picks Codex.
- Codex builds run with network off (`workspace-write`), so a build that needs `gh` or package downloads fails.
- The house hooks need Python 3.14, which is the system `python3`. Older interpreters fail closed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
