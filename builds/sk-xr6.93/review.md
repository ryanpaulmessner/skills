# Review: sk-xr6.93

## Round 1 (at 8c9924d)
- Harness shape matches `claude` and `agy`: separate branches; start, restart, resume (fix rounds and fallback) and workers all call `install_codex_guard`. No bypass: `--sandbox workspace-write --ask-for-approval never`, with the house hook as a session-only PreToolUse hook on Bash and apply_patch. The launch refuses unless Codex reports the hook `trusted`.
- **Important (Spec):** a factory worker in the main checkout got a session `projects` trust override. The owner's rule (sk-q-c504017e06f09b25) is trust only for worktrees `launch.py` created. Sent back.
- Open items taken to others:
  - apply_patch payload unverified: the owner chose to merge and check on the first real Codex build (sk-q-6e41da8b1bd81dc6).
  - `docket-owner.py` needs Python 3.14 by design (dotfiles coordinator).
  - Network is off under `workspace-write`: noted in the PR.

## Round 2 (at d1a06ce)
- The `projects` override is passed only for a build worktree. Hook and hook-trust overrides are unchanged. Tests cover both. A live check against Codex 0.179.0 on a scratch main checkout found the hook `trusted`, with no projects override.

Result: pass.
