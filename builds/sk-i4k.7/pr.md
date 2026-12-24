## Summary

Codex rollouts in the code-review eval no longer load the user's Codex config, so the owner's MCP servers don't start inside a rollout, and every call pins its reasoning effort.

```diff
 evals/code-review/runner.py exec_argv
   codex exec …
+    --ignore-user-config                    # skips $CODEX_HOME/config.toml; auth still comes from CODEX_HOME
+    -c model_reasoning_effort="medium"      # REASONING_EFFORT
```

Nothing in `~/.codex` is written.

Tickets: sk-i4k.7

## Evidence

- **Before:** a real `codex exec` against the local mock model, with a throwaway `CODEX_HOME` whose config holds a stub MCP server, starts the stub (its marker file is written).
  **After:** with the runner's argv, the stub doesn't start, and `codex_mcp_startup` is absent from stderr. That's `McpConfinedCodex`, which has both runs as a control.
- `ExecArgv`: the argv carries both overrides.
- `python3 -m unittest discover -s evals/code-review`: 81 OK, with none skipped. `scripts/check.py`: 0 errors.

Not verified: a real call against the account under the new flag, since the brief forbids spending quota. The help text says auth still comes from `CODEX_HOME`. With the user config skipped, a call without `model` gets Codex's built-in default. Current callers pass the model explicitly.

## Merge Danger

**Door:** two-way

**Blast Radius:** eval runs

It affects only the code-review eval's Codex calls.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
