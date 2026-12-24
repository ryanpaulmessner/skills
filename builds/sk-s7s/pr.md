## Summary

Build sessions start with no GitHub credentials. "Builds never push" now holds because they can't, not only because a hook refuses them. Coordinators keep their credentials and still push and open PRs. A build's gate run now takes its base from the main checkout's local tracking ref, so it needs no network.

```diff
 launch.py build env (start, restart, resume; pi and agy)
+  unset GH_TOKEN, GITHUB_TOKEN, GH_ENTERPRISE_TOKEN, SSH_AUTH_SOCK
+  GH_CONFIG_DIR = fresh empty per-build dir
+  git: SSH identities off, HTTPS credential helpers off, GIT_TERMINAL_PROMPT=0
 closeout.py gate (builder)
-  git ls-remote origin HEAD
+  base from the main checkout's local tracking ref; receipt records base_source: local_tracking_ref
 closeout.py publish (coordinator)   unchanged: reads origin, merges a moved base
```

Tickets: sk-s7s

## Evidence

- **Before:**
  - the launch test found all five token and agent variables passed through to the build
  - in a credential-free terminal, `closeout.py gate` failed at `git ls-remote --symref origin HEAD` before running anything
- **After:** a scratch Herdr terminal running the real build launch wrapper printed:

```text
gh auth status exit: 1
git@github.com: Permission denied (publickey).        SSH origin read exit: 128
could not read Username for 'https://github.com'     HTTPS credential fill exit: 128
local commit exit: 0
manifest gate exit: 0
```

  From the same worktree, the coordinator's shell reads origin over SSH, exit 0. No network push was tried in either case.
- Focused launch and close-out tests pass, including a moved base during publish with a builder receipt present.
- Gates at f12bb81, run in a credential-free terminal: `scripts/check.py` and the dispatch suite on both Pythons all pass.

This is launch-environment isolation, not an OS sandbox. Terminals that are already running keep their environment until relaunched. No live agy or macOS probe was run.

## Merge Danger

**Door:** two-way

**Blast Radius:** every build start

Any build step that silently read GitHub would now fail. None was found besides the gate base, which this fixes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
