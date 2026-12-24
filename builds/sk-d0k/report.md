# sk-d0k build report

## Changed

- `skills/dispatch/scripts/hc_version.py` pins `hc 0.1.23`. `coordinator-start` is silent for the pin; for a different version it prints one stderr warning with the check command and continues, leaving headless stdout unchanged.
- `skills/dispatch/scripts/hc-contract.py` launches a labelled scratch shell, finds it by label, checks send, wait and both read forms, then kills and removes it. Cleanup uses a unique name so it still works when launch succeeds but its reply cannot be decoded.
- `skills/dispatch/recovery.md` records the upgrade check. Dotfiles was not edited. Its upgrade step should run `python3 "$HOME/dev/utils/skills/skills/dispatch/scripts/hc-contract.py"` after the new `hc` is active and surface a nonzero exit. Update the pin only after a pass.

## Evidence

Final live run from the build worktree:

```text
$ time python3 skills/dispatch/scripts/hc-contract.py
hc 0.1.23 contract passed: run, ls --label, get, send, wait, read, kill, rm (t34t removed)
real    0m4.323s
```

`hc ls --all --label scratch=1 --json`, filtered to names starting `hc-contract-`, returned `[]`. Two overlapping live runs also passed (`t344`, `t345`, about 2.08 s each); the listing for `ticket=sk-d0k-check` returned `terminals: []`. Manual CLI probes `t33t` and `t33w` were also removed. No Pi test sessions were started.

TDD: the first coordinator test failed because stderr had zero warning lines on `hc 0.1.24`; the first contract test failed with `hc contract not checked` before implementation. The passing tests cover silent pinned startup, a one-line warning with valid headless JSON on the untested version, a wrong `hc ls --label` shape, a malformed launch reply, and tty echo without a shell reply. Failure cases also check that no fake terminal record remains.

## Review notes

- **Standards:** Ready. Reviewed against `7743fb0fc7b54e3673247f5bd0f3389e5c830a4c`; `git diff --check` is clean. Python 3.9 gate passed. The probe is a linear CLI adapter with bounded calls and unconditional cleanup, not a new dispatch lifecycle. Two old test assertions were updated to expect the version probe before listing and still prohibit any subsequent calls on a failed listing.
- **Spec:** Ready. Required lifecycle calls and warning behavior are covered. The check does not drive a real coordinator session or validate agent-specific fallback calls (`keys`, `interrupt`, etc.); those are outside this scratch-shell contract.
- **Risk:** Ready. Two overlapping live probes found and removed only their own named records; a fake malformed launch response also proved cleanup does not depend on the returned address. A broken `hc kill` or unreachable core can prevent cleanup; the check reports the unique name on cleanup failure. No Critical or Important findings remain.

## Commit and final gates

Passing HEAD: `a6555f7fb0648804b7ac6110b8f44e7dd26d53bc` (`feat/sk-d0k-hc-contract`). Clean worktree.

Recorded in `~/dev/utils/skills/builds/sk-d0k/gates.json` at that HEAD, in order (all exit 0):

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

`closeout.py gate sk-d0k` returned `check_gate sk-d0k: ok` and `gates feat/sk-d0k-hc-contract: ok`. The first invocation hit the tool's 360 s timeout; all three gates passed on the longer rerun at the same HEAD. `docket check` returned `valid: true` with unrelated ticket warnings.

Remaining work outside this build: wire the upgrade command in dotfiles. No push, PR or merge from this session.
