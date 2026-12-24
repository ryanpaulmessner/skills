# Report: sk-stz

## What changed
Fast-forwarded `fix/sk-stz-bare-shell` from base `e53e604759d56eb01a230d13b9f380a1fed5c008` to `eed9df54b7c39b5302f38f7af84f5fd0d6d23134`, then hardened `retire()` and added full `--pair` / `owner-chat` test coverage and doc wording in `4abe9f9c3aa760f4c23d4836368295d80ab593cc`:

- `skills/dispatch/scripts/coordinator-start`:
  - `agent_running(row)` (`eed9df5`): matches `docket-core/src/herdr.rs` `foreground_agent()` — requires non-empty `status.app` and `foreground.name` equal to `status.app` (or `'claude'` when `status.app == 'claude-code'`). Blocked agents (`status.state == 'blocked'`) with the agent still in the foreground remain live.
  - `existing()` (`eed9df5`): checks `agent_running(row)` across `coordinator`, `owner-chat`, `issue-chat`, and `global-coordinator`; live terminals with no foreground agent are returned in `stale` instead of `live`.
  - `retire()` (`eed9df5` + `4abe9f9`): drops `role=` and closes idle stale shells (which otherwise hold the role's terminal name) and returns the newest valid `session` UUID + `session-agent` to resume. Hardened in `4abe9f9` to:
    1. Reject rows with missing/empty `argv` (previously `None != None` evaluated `False` and would kill an unverified terminal).
    2. Validate every stale terminal before mutating any of them (prevents killing an idle shell when another stale shell in the batch is busy).
    3. Sort stale shells by `created_ms` so the newest valid `session` label wins when multiple stale shells exist.
    4. Remove dead `kind` local variable and unused `role` parameter.
  - `ensure()` (`eed9df5` + `4abe9f9`): uses the shared `retire()` helper for both `coordinator` and `owner-chat` (`--pair`), resuming the retired shell's `session` unless `--fresh` or an incompatible agent was requested, and falling back to `recovery()` / fresh launch when no valid `session` label is present.
- `skills/dispatch/scripts/test_coordinator_start.py`:
  - Added tests covering `--pair` with bare-shell `owner-chat` (both `status=None` and stale `status` with `zsh` foreground), `--pair --headless --json` (docket pair button path), `--pair --fresh`, bare-shell `owner-chat` with missing/invalid `session` label starting fresh, live agent `owner-chat` staying "already running", both `coordinator` and `owner-chat` bare shells recovering together (including `session-agent=pi`), busy or missing-`argv` `owner-chat` shell refused without closing, and multi-stale atomicity when one stale shell is busy.
- `skills/dispatch/recovery.md`:
  - Updated the bare-shell recovery note to cover both coordinator and owner-chat tabs.

## Evidence

### `hc get --json` reachability match and live probes
Matched fields against `docket-core/src/herdr.rs` (`Terminal::foreground_agent`):
- `status.app` (non-empty string)
- `foreground.name` (`== status.app`, or `'claude'` when `status.app == 'claude-code'`)
- Idle-shell safety check in `retire()`: non-empty `argv` and `foreground.argv == argv`.

Read-only probe of `t2fx` (bare-zsh `role=owner-chat` after Herdr restart):
```json
{"address":"t2fx","argv":["/usr/bin/zsh"],"cwd":"~/dev/utils/skills","foreground":{"argv":["/usr/bin/zsh"],"cwd":"~/dev/utils/skills","name":"zsh","pid":5151},"labels":{"herdr.seen":"14","herdr.space":"skills","role":"owner-chat","session":"e1829b60-7203-4980-ade7-9f4ad162850a","where":"skills / chat"},"name":"skills-chat","state":"live","status":null}
```
`agent_running(t2fx)` -> `False` (`status` is `null`, `foreground.name` is `"zsh"`). `argv` matches `foreground.argv` -> idle shell, eligible for `hc label t2fx role=` + `hc kill t2fx` + resume `e1829b60-7203-4980-ade7-9f4ad162850a`.

Read-only probe of `t2j7` (live Claude `role=coordinator`):
```json
{"address":"t2j7","argv":["claude","--session-id","23b19471-656d-4f7f-ad0f-2ee84c83d06b","..."],"cwd":"~/dev/utils/skills","foreground":{"argv":["/usr/lib/claude-code/claude","--session-id","23b19471-656d-4f7f-ad0f-2ee84c83d06b","..."],"cwd":"~/dev/utils/skills","name":"claude","pid":248743},"labels":{"herdr.seen":"3","herdr.space":"skills","role":"coordinator","session":"23b19471-656d-4f7f-ad0f-2ee84c83d06b","where":"skills / coordinator"},"name":"skills","state":"live","status":{"app":"claude-code","msg":"...","state":"working"}}
```
`agent_running(t2j7)` -> `True` (`status.app == "claude-code"` and `foreground.name == "claude"`).

### TDD red-green
- Added the new tests first and ran `python3 -m unittest skills/dispatch/scripts/test_coordinator_start.py`:
  - Observed `test_pair_owner_chat_busy_or_unverified_shell_is_never_closed (shell={'argv': None, 'foreground': None})` FAIL (`returncode 0` — `retire()` closed the unverified terminal because `None != None` was `False`).
  - Observed `test_retire_refuses_all_when_any_stale_shell_is_busy` FAIL (`hc label` and `hc kill` ran on `t4` before refusing on busy `t5`).
- Applied the `retire()` fix and re-ran `python3 -m unittest skills/dispatch/scripts/test_coordinator_start.py`: `Ran 77 tests in 40.478s — OK`.

### Final gates (recorded via `closeout.py gate`)
- Passing HEAD: `4abe9f9c3aa760f4c23d4836368295d80ab593cc`
- Exact command:
  ```bash
  (cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-stz --gate "python3 -m unittest discover -s skills/dispatch/scripts" --gate "uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts" --gate "python3 scripts/check.py")
  ```
- Output:
  ```
  check_gate sk-stz: ok
  gates fix/sk-stz-bare-shell: ok
  ```

## Review findings (against `e53e604759d56eb01a230d13b9f380a1fed5c008`, including `eed9df5`)

### Standards
- Fixed before final commit: removed dead local variable `kind` and unused `role` parameter in `retire()`.
- Open (Minor): in `existing()`, when `ticket is not None`, `verified_terminal()` fetches `hc get` and line 177 fetches `hc get` a second time for the same terminal. Low-frequency `issue-chat` path; left untouched to avoid unnecessary churn in `verified_terminal`.
- Result: 0 Critical, 0 Important, 1 Minor.

### Spec
- Checked against `docket show sk-stz`, brief, and scope update `sk-q-17a92bb7a92bc9a0`: both `coordinator` and `owner-chat` (`--pair` and `--pair --headless --json`) treat live bare-shell terminals as stale, drop `role=`, close idle shells, resume valid `session` labels (or start fresh when absent/invalid/`--fresh`), keep live/blocked agents as "already running", and refuse busy shells.
- Result: 0 Critical, 0 Important, 0 Minor.

### Risk
- Fixed before final commit (Important):
  1. Missing `argv` and `foreground` on a stale row previously satisfied `(row.get('foreground') or {}).get('argv') == row.get('argv')` (`None == None`), risking killing an unverified terminal. Now requires truthy `argv`.
  2. Multi-stale retirement previously mutated earlier idle rows before checking later busy rows. Now validates all stale rows before issuing `hc label` or `hc kill`.
- Verified safe: `ensure()` holds `fcntl.flock(LOCK_EX)` on the repo directory; blocked agents are treated as live so interactive prompts are never killed; Python 3.9 compatibility verified via `uv run --python 3.9`.
- Result: 0 Critical, 0 Important, 0 Minor.

## Commits
- `eed9df54b7c39b5302f38f7af84f5fd0d6d23134` — `fix(dispatch): replace coordinator tabs left as bare shells (sk-stz)`
- `4abe9f9c3aa760f4c23d4836368295d80ab593cc` — `fix(dispatch): harden stale shell retirement and cover owner-chat pair recovery (sk-stz)`

## Remaining work
None. No child test terminals were started.
