# sk-czw build report

## What changed

- `closeout.py tip-merge <ticket>` (or `--pull <url>`) tests a clean `--no-ff --no-edit` base-tip merge in a detached worktree. After the recorded gates pass, it rechecks the PR, base and origin branch, fast-forwards the build branch, and pushes it. A conflict or failed gate leaves both branch tips unchanged and sends a `launch.py round` with Git’s output or the gate log. It refuses a PR that is only behind or whose merge state is unclear.
- `closeout.py approved` validates an `approval_carried` verdict’s `approved_head` but prints the merge command pinned to the current head. A `blocked` verdict lists each blocker and prints no merge command. `hand-over` and `queue` still require direct approval.
- Updated `skills/dispatch/closeout.md`. Reconciled the verifier’s docket model through #422 and pinned `a06b132fabe9f8bf3f1b0653199b6004657faa2d`. The model covers direct and carried approval, work-branch record policy, records-only permission, and open or unreadable blockers. Docket’s pull code had no changes from that pin through `793ad20291e89ba9098e58b966c2a83f140f1ef5`.

## Evidence

- Nine focused CLI tests passed. The positive carry and blocker tests first failed on the old approval path. The only-behind test failed against the registered `tip-merge` stub before the command was built. The new tip-merge tests use a real local bare remote and the real `launch.py round` workflow with fixture services: they inspect the pushed commit’s two parents and tree, confirm the gates tested that exact SHA, and verify that conflicts, failed gates and a base move leave the branch tips unchanged.
- Formal check: no rule breaks. All 24 mutants were caught, including accepting a carried verdict without a valid source SHA or for a different head. The final gate ran with the installed dot-i65 hook, which accepts `approval_carried`.
- Main checkout `docket check`: `valid: true`, no errors. Existing epic and claimed-build warnings remain.

## Review findings

- **Standards:** No open Critical or Important findings. The command uses the existing closeout plan, gate runner and launch round; it does not add a parallel workflow. Python 3.9 gate passed.
- **Spec:** No open Critical or Important findings. Both selectors, exact gate rerun, no publish on conflict/failure, only-behind refusal, pinned carry, and blocker diagnostics were checked against the brief and docket decisions 11 and 23. A `--self` build has no worker to send to, so the failure is reported to the coordinator instead.
- **Risk:** Branch and gate-receipt mutation happens only after the detached merge and gates succeed; bare-remote tests verify that boundary. The PR, origin ref and base are rechecked before a non-forced push. GitHub can still change after the last read; the formal verifier does not claim atomic badge or blocker freshness. No live GitHub write was attempted from this build. Publish/merge and any integration with concurrent closeout changes stay with the coordinator.

## Commit and final gate

Commit and passing HEAD: `79090ef2308d4ee5ee5ceb52499eb8672322bc95` on `feat/sk-czw-tip-merge`. Review base: `7743fb0fc7b54e3673247f5bd0f3389e5c830a4c`. The worktree is clean. No child terminals were started.

Ran from `~/dev/utils/skills`:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-czw \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/mutants.py' \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts'
```

```text
check_gate sk-czw: ok
gates feat/sk-czw-tip-merge: ok
```

`builds/sk-czw/gates.json` records all five exits as `0` for the passing HEAD, with fetched base `178f10dbea0a016088b58b4fd1da929d0f98ab14`. The first invocation hit the shell tool’s 900-second timeout; the identical monitored rerun completed and wrote the receipt.
