# Review: sk-xr6.92 at b3f1b65

Coordinator self build, reviewed by the coordinator against the ticket and instruction f4dc85aa5241.

## Standards
- Follows the existing harness shape: the `agy` branches in `launch.py` and `model_fallback.py` get a `claude` sibling. No shared abstraction was added.
- Tests use the existing CLI stubs and a temporary HOME. The unit tests set `CLAUDE_CONFIG_DIR`, so no test touches the real `~/.claude.json`.

## Spec
- Start, restart, round (fresh session), resume and factory workers all build a `claude` command with `--permission-mode auto`. None uses `--dangerously-skip-permissions` or `bypassPermissions` (instruction f4dc85aa5241).
- Folder trust is recorded only for the build worktree, never a main checkout (answer sk-q-c504017e06f09b25). A live probe (t7qn) showed the trust screen stops an untrusted folder.
- **Gap (Important, follow-up):** `launch.py fallback` has no action for app `claude-code`. A Claude Code build that hits its own usage limit stops with "inspect stopped build" and needs the coordinator. Claude Code's limit text hasn't been seen, so parsing it now would be guesswork. Filed as a follow-up.
- **Gap (Minor, existing):** a build that already has a report can't change harness (`restart` refuses). sk-xr6.91 is in that state.

## Risk
- Model choice for every new launch with no `--model`: the Claude Code entries sit after every Pi entry, so they're used only when all Pi entries are limited.
- `~/.claude.json` is also written by running Claude Code sessions. A concurrent write could drop the trust key. Trust is written just before launch, and a dropped key shows as a blocked startup, which the startup check reports.
- `factory/factory.yaml` changes: foreman's coordinator gets the merge SHA.

Result: pass, with the follow-up filed.
