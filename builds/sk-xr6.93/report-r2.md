# sk-xr6.93 report, round 2: no trust override for a main checkout

Status: complete for brief-r2. Open items 2–4 from report.md are left as they were, as the brief asks.

HEAD: `d1a06ce` (`fix(sk-xr6.93): no Codex trust override for a main checkout`) on `feat/sk-xr6.93-codex-harness`.

## What changed

- `skills/dispatch/scripts/launch.py` `codex_overrides`: the `projects={<tree>={trust_level="trusted"}}` override is passed only when the session folder is not `main_checkout(tree)`. A factory worker in the main checkout gets no projects override. The `hooks.PreToolUse` and `hooks.state` overrides are unchanged.
- No code path runs unguarded. `install_codex_guard` still asks Codex for `hooks/list` and refuses the launch unless the house hook is reported `trusted`. That refusal covers a main checkout the same way.
- Tests:
  - `test_codex_harness`: `test_build_worktree_gets_a_projects_trust_override_and_main_checkout_does_not`. A build worktree gets the override; the main checkout gets none; the hook and hook-trust overrides are present in both.
  - `test_launch`: the factory worker command has no `projects=` argument (`test_codex_worker_launch_uses_guard_and_configured_effort`); the build restart command still has it (`test_restart_in_codex_starts_guarded_codex_in_the_worktree`).

## Evidence

- Focused tests, `TMPDIR=/var/tmp nice -n 19 python3 -m unittest test_codex_harness test_launch -k codex -k claude -k agy`: 39 tests, OK.
- Live check against real Codex 0.179.0 (no model call), on the scratch main checkout `/tmp/claude-1000/s/708250725704/scratchpad/probe-main`: `launch.install_codex_guard(main)` returned with no `projects=` argument and `hooks.state` present. Codex reported the house hook `trusted`, so the launch is not refused. The refusal branch is therefore not exercised against real Codex (Codex trusted the hook without the override).

## Gates

Closeout gate at `d1a06ce`, run from `~/dev/utils/skills` in terminal `t7sb`, `TMPDIR=/var/tmp`:

```
closeout.py gate sk-xr6.93 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

Result: `check_gate sk-xr6.93: ok`, `gates feat/sk-xr6.93-codex-harness: ok`. Terminal `t7sb` finished with exit 0.

## Review

- Standards and Spec: the change is seven lines of logic plus tests, and it applies the owner rule as written. The round-1 code review (report.md) still covers the rest of the diff; I did not re-run the full `code-review` axes for this 7-line change. Say if you want that run again.
- Risk: no new persistence, wire format or shared config. The override is session-only (`-c`), so `~/.codex` is untouched.

## Commits this round

- `d1a06ce` fix(sk-xr6.93): no Codex trust override for a main checkout.

## Remaining work

None in this brief. Open items 2–4 from report.md stay open for the owner and the dotfiles repo, as the brief says.

## Try it

Not user-facing. No preview or walkthrough.
