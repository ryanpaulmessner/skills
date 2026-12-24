# sk-xr6.56 build report

## What changed

`skills/dispatch/scripts/launch.py` now logs `design → build` when startup fallback successfully continues the real build after a design round. The new row uses the same factory edge and `design-question` gate as a confirmed start. It does not change model selection or mockup fallback.

`skills/dispatch/scripts/test_launch.py` covers the CLI path from a retired design round through prepare, unconfirmed start, and successful fallback. The factory verification skill drops finding D and tests that deleting the new row makes the model fail. Finding E was resolved independently by sk-xr6.57 on main; the merge kept both fixes and both mutants.

## Evidence

- RED: `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_fallback_after_a_design_round_logs_design_to_build` failed at the post-fallback assertion. The last stage was still `('prepare', 'design', 'allowed')` rather than `('design', 'build', 'allowed')`.
- GREEN: The new test and five adjacent launch/fallback tests passed on the final head. The regression asserts the persisted transition, its gate, and the docket stage.
- `python3 .claude/skills/verify-factory-stage-log/replay.py prepare 'launch design round' prepare 'startup fallback' 'publish visible' published approved merged retired` logged `design → build` and continued to `end`. The replay warned about omitted review heads because it supplies no head; it showed each edge as allowed.
- TLC found zero rule breaks across 841 NoFaults and 3,151 OneFault states. The check caught every mutant, including deletion of the new row (`StartTracked`: build is building, log says design).

## Review

- **Standards — Ready.** One row in the existing state table, with CLI and mutation coverage. No new dependency, suppression, or unrelated cleanup. The final diff passed `git diff db165e1...HEAD --check`.
- **Spec — Ready.** The new transition is the existing allowed edge. Finding D is no longer reported, and the final diff leaves the factory graph, the model rules, closeout, and docket untouched relative to the merged base.
- **Risk — Ready.** The stage write still runs only after successful continuation and uses the existing `factory_step` path. The CLI tests show that unconfirmed pinning stays at `prepare`, normal startup fallback still logs `prepare → build` once, and fallback for an already-running build leaves its stage unchanged. No log format or locking change. No open Critical, Important, or Minor findings.

## Final gate

Passing HEAD: `0cb888cb07ec3bae279324de447cf4dcf5cf3cbf`, with base `db165e140dea7e5c70ac310bcccfe84dcb186aaa`. Fix commit: `27b6755`; merge commits: `7a41aa8`, `9984b40`, `0cb888c`. Worktree clean.

All seven commands exited 0 (receipt: `builds/sk-xr6.56/gates.json`):

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

Final terminal `t5w6` exited 0:

```text
check_gate sk-xr6.56: ok
gates fix/sk-xr6.56-fallback-after-design: ok
```

The intermediate run at `9984b40` failed two `test_closeout` process-group timeout assertions (`gate-fail-1.log`). Both passed in a focused rerun after merging `db165e1` and in the final full suites. Gate terminals `t5sk`, `t5th`, `t5v7`, and `t5w6` have exited. No scratch pi sessions were started.

## Remaining work

No build work remains. Publish and PR are with the coordinator. No live provider refusal or browser check was run; the CLI tests fake Herdr and docket, and this ticket has no UI change.
