# sk-xr6.52 build report

## What changed

`skills/dispatch/scripts/launch.py` keeps all existing `- Runner: ` lines alongside the stage log when `prepare` replaces a retired build's fields. It copies by prefix in file order, so new receipt kinds need no launcher changes.

For the picked-design path, Foreman row 11 should run these commands in order with the same fills file:

```sh
python3 "$D/launch.py" prepare "$ticket" --name "$name" --branch "$branch" --from "$fills"
python3 "$D/launch.py" fill "$ticket" --from "$fills"
python3 "$D/launch.py" start "$ticket"
```

`prepare --from` uses the same early `after_pick` admission as `go --from`. The fills distinguish the real build from another mockup round. If the grant is waiting, `prepare` returns without rewriting the loop, creating a worktree, or writing a brief. After a grant notice, retry the same `prepare` command. `prepare` does not fill or start the build, and `start` still checks both current design approval and the live grant. Row 11 keeps its three effects. No factory table, Docket ranking, or manual `go` invocation changed.

## CLI evidence

- `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_prepare_real_build_preserves_design_runner_receipts_in_order` first failed with `[]` instead of the three original lines. It passed after the prefix change, including the unknown receipt kind.
- `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_split_real_build_after_pick_takes_ranked_slot_before_prepare` first failed with `0 != 2: Preparing worktree` after the parser accepted `--from` but before it used the fills for admission. It passed with the shared check: a waiting ask leaves the old loop byte-identical, and a granted ask supports `prepare`, `fill`, and `start` through `design → build`, with no duplicate ask at `start`.
- Eight focused CLI tests passed together. They include manual `go` asking before prepare, a mockup revision using `design_round` rather than `after_pick`, and `start` refusing a `new` grant in place of `after_pick`.

## Review notes

### Standards

Ready. The two launch paths share the existing admission code. The receipt change uses the existing prefix constants and loop lock. No new transition or second receipt store. The build diff against both the brief base and the merged base touches only `launch.py` and `test_launch.py`. `git diff --check` is clean for those files. The full diff against the brief base reports whitespace in the inherited `builds/sk-xr6.49/model-update.patch`; that file was not edited here.

### Spec

Ready. The CLI regressions prove receipt retention and early ranked admission for row 11. Row 10 and manual `go` keep their existing behavior. Foreman still needs to add `--from` to its row 11 `prepare` call. That caller is outside this worktree's scope.

### Risk

Ready. The load-bearing check is that a waiting grant leaves the retired loop unchanged and a confirmed `after_pick` grant lets the split launch start. The real launcher exercised against fake Docket and hc proves that at level 4. `start` still rejects a wrong grant, and a mockup revision cannot use the real-build admission path. No live Foreman run or real owner pick was tested. No browser check applies.

No open Critical or Important findings. `docket check` returned `valid: true` with unrelated ticket warnings. The final worktree is clean.

## Final gate

Code commit `02811c621dcdb64df9e0d3a51998202db005282a`. Merged the coordinator's local main tip `b70f38a729e906137362430bcf57ffdf4a0b83b3` without conflicts. Passing HEAD: `e996c4aed0bddc1d0690e92f9be2a89fa7b2b09b`.

From `~/dev/utils/skills`, ran in Herdr terminal `t5rp`:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.52 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

```text
check_gate sk-xr6.52: ok
gates fix/sk-xr6.52-after-pick-split: ok
```

Exit 0. `builds/sk-xr6.52/gates.json` records all seven commands with exit 0 at the passing HEAD. Herdr terminals `t5r1` (pre-merge gate) and `t5rp` (final gate) have exited. No child agent sessions were started. No push or PR.
