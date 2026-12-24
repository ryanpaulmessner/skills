## Summary

Builds can now run in agy (Google's Antigravity CLI) as well as Pi, guarded by the same house checks. A fallback-list entry `agy:<model>` launches an interactive agy session with `--dangerously-skip-permissions`. Each build's worktree gets a guard hook that runs `~/.claude/hooks/` on every tool call. When Neon hits its limit in agy, new launches go back to Pi.

```diff
 launch.py start <ticket>
-  hc run … pi --model <provider/model> <brief prompt>
+  harness, model = parse(selected)          # "provider/model" -> pi, "agy:<model>" -> agy
+  if agy:
+    install_agy_guard(worktree)             # .agents/hooks.json, matcher "*", git-excluded
+    hc run … agy --settings '{"trustedWorkspaces":[<worktree>]}'
+                 --model <model> --dangerously-skip-permissions -i <brief prompt>
+  else: hc run … pi --model <provider/model> <brief prompt>
+  loop.md: - Harness: agy|pi   - Model: <model>
```

```text
pi/house-guard/agy-hook.py   (agy PreToolUse, always exit 0 with a decision)
  read_file, search_web, update_steps, ask_question      -> allow
  manage_task list|status|kill                           -> allow
  run_command   -> docket-owner, block-dangerous-shell, block-sensitive-commit
  write_file, edit_file -> docket-owner (check-file.py)
  anything else (run_workflow, invoke_subagent, swarm, MCP…) -> deny
  one 10-second deadline, so agy's 30-second hook timeout never fails open
```

Other changes:
- `launch.py fallback` on an agy build marks `agy:<model>` limited, so new launches use the next listed unlimited entry (Pi). It leaves the running agy build in place and does not switch it.
- `model set` and `model show` accept `agy:<model>`, checked against `agy models`. `round` sends fix rounds to an agy build.
- `loop_record.py` reads `Harness:` and its restart and switch lines.

The guard is written into each build's worktree, not `~/.gemini/config/hooks.json`, so the owner's own agy sessions are untouched. Merged with sk-h4j: the fallback still reads hc's native error and skips Pi's `/bug` hint.

Tickets: sk-mav

## Try it

After merge, from the skills coordinator: `python3 skills/dispatch/scripts/launch.py go <ticket> --name <build> --branch <branch> --model agy:gemini-4-neon-medium --from <fills>`. The build starts in agy with no trust prompt, and `hc get` shows `status.app: antigravity`. Its worktree has an untracked, git-excluded `.agents/hooks.json`, and a bare `rm` inside it is refused. To make agy the default for new builds, run `launch.py model set agy:gemini-4-neon-medium`.

## Evidence

- **Before:** sk-mav's own first turn in Pi died on `429 You've reached your monthly Google AI Ultra allowance in third-party apps`, and Astra was out too. The build had to be started in agy by hand, with no guard and a trust prompt the coordinator answered.
- **After:** live scratch agy terminals, each killed afterwards:
  - `t2nb`, `t2nj`, `t2nq`: the brief arrived as the first message. `hc wait` returned `status: done, turn: 1`. With `trustedWorkspaces` there was no trust prompt.
  - With the worktree's pre-written `.agents/hooks.json`: `rm README.md` was refused with `BLOCKED: bare rm is blocked`, and `git push origin main` was refused with `agents may only push a named feature branch…`. `run_workflow` was refused as an unguarded tool. `read_file`, `edit_file`, `write_file` and `git status` went through. `git status` stayed clean, tracked `.agents/skills/…` files were unaffected, and `~/.gemini/config/hooks.json` was untouched.
  - `t2nf`: `agy --settings '{"hooks":…}'` was refused (`unknown setting "hooks"`), which is why the hook goes in the worktree.
  - Unit tests: `test_launch` covers the agy command, harness recording, a Neon limit falling back to Pi, refusing unsafe or tracked hook files, and a round to a done agy build. `test_model_fallback` covers specs, catalog and the agy footer. `test_loop_record` covers harness lines. `pi/house-guard/test_agy_hook.py` (11 tests) covers deny-by-default, `manage_task` and a slow hook denied at the deadline. `test_launch`, `test_model_fallback` and `test_loop_record` pass on the merge with main (142 tests), along with the full suite, Python 3.9 and the house-guard tests (gates).

Open, minor: a build can edit its own `.agents/hooks.json` to turn the guard off. The same is true of a Pi build and its guard config, and docket-owner does not cover it.

## Merge Danger

**Door:** two-way. Pi launches are unchanged unless an `agy:` entry is chosen. Revert, or `launch.py model set` back to a Pi model.

**Blast Radius:** medium. Shared launcher, fallback and loop-record code for every repo's builds. A default set to `agy:` runs builds with every permission auto-approved, guarded only by the worktree hook.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
