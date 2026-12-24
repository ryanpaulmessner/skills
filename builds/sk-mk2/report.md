# sk-mk2: hc wait contract

## What changed

`skills/dispatch/scripts/hc-contract.py` omits `HC_TERMINAL_ID` only for the explicit-address `hc wait`. A message to the script's caller can no longer complete the target's wait. The target must still return `reason: timeout` and `ended: false`; a mismatch prints the full JSON reply. The send/read assertions, terminal ownership, and cleanup are unchanged. `skills/dispatch/scripts/test_hc_contract.py` covers both a busy caller and an unexpected exit reply. No hc or dotfiles changes.

## Evidence

- **Live reproduction on hc 0.1.23:** the first instrumented baseline run in the build terminal failed when the coordinator sent a message. The reply was `{"children": [], "ended": false, "exit_code": null, "from": "t2j7", "reason": "message", "signal": null, "status": null, "terminal": "t3ys", "turn": 0}`. A passive stress loop had not reproduced the failure before the message probe. The confirmed trigger is caller traffic, not the shell's reply.
- **Live wait probes:** the labelled shell returned `reason: output, ended: true` when its reply matched `--output`; without `--output`, shell output left the wait running until `reason: timeout, ended: false`. An OSC transition to `done` returned `reason: status, status: done, ended: true`. A quiet live shell timed out with `status: null`. These replies match the documented behavior; no hc defect identified.
- **After the fix:** six instrumented runs in the build terminal each returned `reason: timeout, ended: false` after 1.002–1.003s during the coordinator's second probe burst. A separate loop of the unmodified command `python3 skills/dispatch/scripts/hc-contract.py` passed **50/50 consecutive runs** on the final HEAD (`t417`, exit 0).
- **Live negative control:** redirected only the patched script's wait to already-finished shell `t3x2`. The script exited 1 and printed `hc wait: expected a timeout on the live terminal; got {"children": [], "ended": true, "exit_code": 0, "reason": "exit", "signal": null, "status": null, "terminal": "t3x2", "turn": 0}`.
- **Regression tests:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_hc_contract.py` failed the two new assertions against the baseline (caller message rejected; exit reply missing), then passed all six tests with the fix. Main-checkout `docket check` returned `valid: true` with no errors.

## Review notes

- **Standards — Ready, no findings.** The change is local to the CLI adapter. The comment records a non-obvious dependency behavior. The regression tests exercise the script entry point. No new lifecycle or state machine. Declined: unrelated formatting and refactors.
- **Spec — Ready, no findings.** Reproduced on the pinned version; measured 50 passes and an intentional failure with its real reply. The two unrelated fixture lines in the diff are the brief's mandated sk-xr6.24 cherry-pick, not changes for this ticket. Declined: dotfiles doctor and changes to hc, both out of scope.
- **Risk — Ready, no findings.** The safety fact is that an explicit address still resolves on the same core without caller identity, while caller-directed messages no longer determine its result. Real hc exercised both the live timeout and finished-target failure (proof level 5). The launch retains its identity, and the fixture asserts that `run` still receives it. Declined: behavior on hc versions other than the pinned 0.1.23.

## Commits and final gates

- `d1505a7` — required standalone cherry-pick of `81919a6` (sk-xr6.24 test fixtures).
- `930e96c48c6134a0b3909e5079ec9ab8a14461c1` — fix and regression tests; clean worktree.

Recorded from the main checkout with:

```sh
python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-mk2 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 skills/dispatch/scripts/hc-contract.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts'
```

`t430` exited 0 with `check_gate sk-mk2: ok` and `gates fix/sk-mk2-hc-wait: ok`. `builds/sk-mk2/gates.json` records exit 0 for all three commands at `930e96c48c6134a0b3909e5079ec9ab8a14461c1`.

No remaining build work. All labelled probe/runner terminals have stopped; records for coordinator retirement: `t3x1` (initial loop had a quoting error), `t3x2` (shell exited), `t3x3` (instrumented loop), `t3xg` (status probe killed), `t417` (50-run gate), `t430` (recorded gates). The contract script removed its own temporary targets. No preview or browser checks apply.
