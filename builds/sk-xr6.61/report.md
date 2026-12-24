# sk-xr6.61 — Main checkout lock wait

## What changed

`closeout.py gate` and `publish` wait up to 180 seconds per main checkout lock acquisition, including publish's document collection and post-gate Git phase. On contention they print `waiting for main checkout lock` once per acquisition. On expiry they still refuse and say `retry`. `DISPATCH_GIT_LOCK_TIMEOUT` accepts a positive, finite override in seconds for these two commands. The existing directory lock provides no portable holder identity, so the notice does not guess who holds it.

The other Git lock callers retain five seconds: launch, resume, fallback and round surface a competing registration promptly; `sync-main` and other closeout commands still fail fast instead of queueing behind a busy checkout. Closed-ticket reservation and queue locks still use zero seconds when publish can leave the list for next time, and five seconds to consume or append entries. The owner-ask lock keeps its separate timeout.

No launch scope change: `prepare` holds a consistent snapshot from availability and branch checks through worktree and loop registration; cutting that interval around intervening checks would require dropping and revalidating the snapshot. `start` validates that registration and records the submitted terminal before releasing; it already releases before startup confirmation. `go` releases the prepare lock before fill and takes it again for start. No locks were reordered or made to cover new work.

## Evidence

- Red: `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_gate_waits_past_five_seconds` hit `2 != 0` and `main checkout lock busy after 5s; retry` while a separate process held the real lock in a scratch repository.
- Red: `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_gate_refuses_when_its_main_checkout_wait_expires` returned 0 before the configured timeout was wired, instead of refusing.
- Green: `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k main_checkout` — 3 passed. Gate and publish both proceed after a seven-second holder, emit one wait notice, and gate refuses at `0.2s` without running the command while the lock remains held. Publish uses a scratch origin and fake `gh`; no real PR was sent.
- `docket check` — valid, no errors; existing unrelated ticket warnings.

## Review notes

- **Standards:** Ready. The diff keeps timeout selection at the CLI boundary, reuses the existing lock polling, and adds process-level CLI coverage with no dependencies. No Critical or Important findings. Outside scope: stage-log and publish logic from the merged base.
- **Spec:** Ready. Gate and publish get a minutes-long bounded wait with the existing retry diagnostic. Other callers keep their shorter timeouts, and no launch protection was removed. The default three-minute expiry was not run in real time; the same path was exercised with the shorter configured deadline.
- **Risk:** Ready. The safety fact is that only waiting for the existing lock changes: the lock inode, ordering and release points are unchanged. The process-held CLI tests exercise that fact, and the full suite also covers `test_closeouts_serialize_and_sync_times_out` and `test_real_stop_and_sync_during_gate`. Longer contention can delay a closeout caller, but does not cause the caller to proceed unlocked. No Critical or Important findings.

Remaining work: coordinator publication; no remaining build changes. No browser or fresh pi test sessions. Gate terminals `t5v4` and `t5w9` both exited 0.

## Final gate

Change commit: `caeedcf5053d85394da83ddf303f020c328baa00`. Passing HEAD: `c6386b682b7c2c226568543279525b416a5d4188`, containing `db165e140dea7e5c70ac310bcccfe84dcb186aaa`. Clean worktree.

Recorded via `closeout.py gate sk-xr6.61` from the main checkout, in order:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
3. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
4. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

`builds/sk-xr6.61/gates.json` records exit 0 for all five commands at the passing HEAD. Terminal `t5w9` exited 0 and printed:

```text
check_gate sk-xr6.61: ok
gates fix/sk-xr6.61-checkout-lock-wait: ok
```
