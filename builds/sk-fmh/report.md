# sk-fmh build report

## What changed

Pi still refuses writes when docket-owner cannot check the destination. `pi/house-guard/check-file.py` now displays docket-owner's own message for `QueryFailure`, including `GitTimeout`. Other `ValueError` refusals keep the exact generic message. The checker gets the actual `QueryFailure` class from the existing `runpy.run_path` load, rather than matching by name or adding a dependency. No dotfiles hooks changed.

## Evidence

- RED: `nice -n 19 node pi/house-guard/test.ts` exited 1. The new Pi `write` test got `block: true` and `Docket: ask the owner through a docket question.` instead of the expected `git did not answer within 2 seconds…` message.
- GREEN: The full suite printed `all ok`. It exercises `GitTimeout`, direct `QueryFailure`, and an ordinary refusal through the Pi tool handler. A checker test also covers an older hook without `QueryFailure`.
- `docket check` in the main checkout reported `valid: true`, with no errors and only unrelated ticket warnings.

## Review findings

Reviewed against `178f10dbea0a016088b58b4fd1da929d0f98ab14`.

- **Standards:** Ready. No findings. The change reuses the existing hook load and shipped test seam.
- **Spec:** Ready. No findings. Both refusal paths still block, and only `QueryFailure` and its subclasses get the hook's message. The diff touches only the two allowed files.
- **Risk:** Ready. No findings. The load-bearing fact is that the Pi tool handler still receives a refusal for both branches. The integration tests assert `block: true` and the exact message for each branch, and the older-hook test checks exit 1. The suite fixtures raise the timeout exception; they do not stall live git. Live terminal and browser checks were not required.

## Final gate

Commit and passing HEAD: `e98f094534ca2fcf6c48a610d5494df1da20f3d3`. Worktree clean. No remaining work or child sessions.

```sh
(cd "~/dev/utils/skills" && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-fmh --gate 'python3 scripts/check.py' --gate 'node pi/house-guard/test.ts')
```

`gates.json` records exit 0 for both commands in the order shown. Final output:

```text
check_gate sk-fmh: ok
gates fix/sk-fmh-guard-timeout: ok
```
