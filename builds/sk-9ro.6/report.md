# sk-9ro.6 — verified and committed

`fix/sk-9ro.6-tmux-identity` against c4a3504ad5ee763de9e9b6d0c1444c62c8b74141:
- 50c4edeef26d0c43a58fa78e563fcd5ffcebd962 — carried both ticket files unchanged per t75 to resolve shared go-mark hook rejection. `cmp` confirms identical copies. Worktree and main docket checks pass.
- 546b9f4a2f3a61c8f5a06af17c539acd593b0b26 — tmux fix and regression.

No remaining implementation work. Coordinator owns ticket reconciliation, closure and publication. No push or PR.

## Diagnosis and change

Original single test failed at down and cleanup. In its scratch fixture on Linux tmux 3.8, the recorded worker PID was 3274937. Direct list-windows before and after down showed:

```
window name                                      pane_pid dead server  token
@0 devserve-devserve_test3274214-one-56154993de17 3274937  0    3274238 x7d7be034cc1644b8b1138e006cf255c1
@0 devserve-devserve_test3274214-one-56154993de17 (empty)  1    3274238 x7d7be034cc1644b8b1138e006cf255c1
```

`remain-on-exit` retains the pane, not a live process. tmux 3.8 clears `#{pane_pid}` on exit. `owned_window` compared the empty string with `'3274937'` during teardown, misclassifying the same window as foreign. Historical evidence: a26935d records sk-99j's 41/41 coordinator run with unrelated previews filtered, native macOS untested; no tmux version recorded.

`skills/devserve/scripts/devserve_tmux.py` records the stable pane ID at launch and compares it alongside window ID, name, server PID and random token. Only a dead pane can have an empty PID; any supplied PID must match. Socket validation unchanged. Existing entries without pane ID retain the other checks. `test_tmux_integration.py` now stops a scratch worker externally and checks the retained pane, stopped listing and removal. Red before fix: ls raised the identity error. Green after: original and regression together 2/2.

## Standards

Reviewed against supplied base; confirmed the same reviewed code blobs in the three-dot diff plus coordinator-approved ticket copies. No findings. Adapter-only comparison, no lifecycle changes; existing fixtures. `git diff c4a3504...HEAD --check` clean.

## Spec

No code findings. Two full passes; both negative controls detected unsafe success. Systemd and skill docs untouched. No open findings.

## Risk

No critical or important findings. New field additive in private registry; legacy records cannot compare a pane ID never stored. Probe of shipped owned_window with live, retained-PID dead and empty-PID dead windows for new and legacy entries, then changed name, wrong PID, blank live PID, wrong server, different pane and foreign token: `6 owned cases accepted; 6 identity mismatches refused`. No lock or signalling changes. Native macOS and older tmux not run. Cheapest pre-merge check: rerun the original and new test with DEVSERVE_INTEGRATION=1.

## Negative control (scratch copy deleted)

Disabled both distinct guards: window identity in owned_window and socket identity in read. Output excerpts:

```
ERROR: test_foreign_window_is_not_killed
    self.assertNotEqual(result.returncode, 0)
AssertionError: 0 == 0
During handling of the above exception, another exception occurred:
subprocess.CalledProcessError: ... set-option ... returned non-zero exit status 1.
FAIL: test_wrong_socket_cannot_drop_live_preview
    self.assertNotEqual(result.returncode, 0)
AssertionError: 0 == 0
Ran 2 tests in 3.672s
FAILED (failures=1, errors=1)
```

The first test's finally could not restore the token because the mutant had killed the window. Both tests passed unmodified in both full runs.

## Final gates

```
DEVSERVE_INTEGRATION=1 python3 -m unittest discover -s skills/devserve/scripts
Ran 44 tests in 67.192s — OK
Ran 44 tests in 76.825s — OK
python3 -m unittest discover -s skills/dispatch/scripts
Ran 26 tests in 2.773s — OK
python3 scripts/check.py
68 skills, always-on ~2468/2500 tokens, 0 errors
docket check (main checkout)
{"valid":true,"errors":[]}
```

Real `devserve ls --json` before and after runs: `{"main_units": [], "previews": []}`. No matching `devserve-devserve_test*` user units, zero Postgres databases prefixed devserve_test, no devserve-test- sockets in /proc/net/unix. Pre-existing untracked `.pi/` left alone.
