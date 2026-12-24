# sk-i4k.7 report: confine Codex rollouts

Status: complete for the ticket's done criteria. No push, PR or merge.

## What changed

- `evals/code-review/runner.py`
  - `exec_argv` now adds `--ignore-user-config`, so `$CODEX_HOME/config.toml` is not read and user MCP servers do not start.
  - It also adds `-c model_reasoning_effort="medium"` on every call, from a new constant `REASONING_EFFORT`.
  - Auth still comes from `CODEX_HOME`. No scratch `CODEX_HOME` is needed, so the fallback was not used.
- `evals/code-review/test_runner.py`
  - `ExecArgv`: the argv carries `--ignore-user-config` and the effort pin.
  - New `McpConfinedCodex`: a real `codex exec` against the local mock model, with a throwaway `CODEX_HOME` whose `config.toml` holds a stub MCP entry. The stub touches a marker file when it starts.
    - Control: without the flag, the stub starts (marker exists).
    - Runner argv: the stub does not start, and `codex_mcp_startup` is absent from stderr.
- `evals/code-review/README.md`: documents both overrides in the Phase 0b section. States that effort is `medium` because the spec names no value.

Why the override is the right switch: `codex exec --help` documents `--ignore-user-config` ("Do not load `$CODEX_HOME/config.toml`; auth still uses `CODEX_HOME`"). Nothing in `~/.codex` was written.

## Evidence

- Commits:
  - `5df64d5` fix(sk-i4k.7): confine Codex rollouts per invocation
  - `a6e1198` docs(sk-i4k.7): document per-call MCP confinement and pinned effort
- Tests were written first and failed (4 failures/errors), then passed after the change.
- `python3 -m unittest discover -s evals/code-review`: 81 tests, OK. `HookInsideCodex`, `HookProof` and `McpConfinedCodex` ran; none skipped.
- Control result: without the flag the stub starts (marker written); with the runner argv it does not start. No lingering `sleep 300` processes after the run.
- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- Closeout gate, recorded at HEAD `a6e1198`:
  ```
  python3 -m unittest discover -s evals/code-review
  python3 scripts/check.py
  ```
  Output: `check_gate sk-i4k.7: ok`, `gates fix/sk-i4k.7-confine: ok`.

## Review findings

- Standards: clean. One comment named a machine-specific config value; I rewrote it generically before committing. Fixed.
- Spec: the argv carries both overrides and the mock-model run starts no MCP server. Met.
- Risk:
  - Wire/public API: `exec_argv` changes for every caller. Open, see below.
  - Shared config: the change is per invocation only; nothing written to `~/.codex` or fixtures.
  - Concurrency: none.
- No Critical or Important findings open.

## Remaining and open

1. **Model is not pinned when `model=None`.** Before, an unset model came from the user's config. Now `--ignore-user-config` means Codex's built-in default applies. Current callers pass `model` explicitly (`builds/sk-i4k.6/run-record/phase0b_run.py`), so nothing changes today. The spec's target (`gpt-6.3-astra`, decision 4) is still untested. Coordinator call: whether the seed run should always pass a model.
2. **Auth under the flag is unverified against the real account.** The mock run needs no auth. The help text says auth still comes from `CODEX_HOME`, but I did not make a real call because the brief forbids quota spend.
3. **`codex_mcp_startup` is only logged on failure.** The stub's successful start logs nothing, so the marker file is the positive evidence. The test checks both.
4. **Other MCP sources** (plugins, project-level config) were not audited. The stub test shows the user config path is closed.
5. `research/skillopt.md` line 461 still describes the Phase 0b exposure. Left alone per scope; the coordinator may want a one-line update.

## Commands and processes

- Stub `sleep 300` processes from the test were not left running (checked with `ps`).
- No terminals started and no `hc` sessions used. Nothing to list for `hc kill`.
- No `## Try it` block: nothing user-facing changed.
- No design round.
