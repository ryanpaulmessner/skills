# sk-sj4 — Grant-only dispatch

## Changed

- `skills/dispatch/scripts/launch.py` requires an unexpired docket grant for the primary ticket and the exact job. New builds and mockups use their automatic grants. Fix rounds (including an in-place send and split `round`/`fill`/`start`), model step-ups, resume, restart, and the build after a pick use finishing-job asks. An ask reply alone does not authorize a start. On docket without `slot`, the old pickup and capacity rules still apply.
- `--self` takes the matching grant via `slot self`. Handing a running self build to a worker requires explicit `docket slot release <ticket>`; `start` then asks for a `resume` grant. Slot release remains best effort after a failed self preparation.
- Updated `skills/dispatch/launch.md` and `skills/dispatch/go-queue.md`. Added fake docket CLI coverage in `test_launch.py` and corrected the launcher integration fake in `test_closeout.py`; `closeout.py` was not changed.

## Evidence

- RED: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_launch.LaunchTest.test_new_start_refuses_free_capacity_without_grant` failed with exit 0 instead of 2 before the fix. The same failure reproduced in `test_round_ask_reply_without_capacity_grant_sends_nothing` and `test_round_cannot_use_another_jobs_grant`: a live round was sent despite missing or mismatched capacity grants. All are covered by the final suites.
- An initial full gate exposed a stale closeout integration fake: it expected `["--help"]` after matching a first argument of `slot`. That accidentally advertised slot support while returning no grants. Corrected the fixture and reran both full suites at the final HEAD. The failed run is retained in `gate-fail-1.log`.
- `docket check` reported `valid: true` and no errors, with existing unrelated ticket warnings. `git diff --check` passed and the feature worktree is clean.

## Review findings

**Standards — Ready.** Admission is a guard on the existing launcher lifecycle, not a second state machine. Tests drive the real CLI against fake docket/Herdr processes. No open findings.

**Spec — Ready.** Covered the matching grant, no grant despite free capacity, lapsed expiry, wrong ticket/job, live-terminal refusal and unchanged loop on rollback, split commands, legacy docket, and explicit self handoff. When docket has already removed a lapsed grant, capacity cannot distinguish it from never granted; the refusal accurately says “not granted or lapsed.” A `go` that already wrote the brief points to retrying `start` on that worktree.

**Risk — Ready.** The load-bearing fact is that neither `next` nor a `slot ask` success can authorize a modern launch. Proof level 4: CLI tests exercise no-grant denial even with `next`, a matching grant with no free capacity, and a false-positive ask reply refusing to send. Fixed two integration issues: the stale fake above, and a failed support probe potentially masking a failed self preparation during cleanup. A capacity read is a snapshot, not an atomic reservation with Herdr; `start` checks again after preparation and relies on docket's grant/expiry contract. The installed CLI exposed `granted`; real-machine grants and terminal starts were not exercised, to avoid taking a real slot. Docket ranking and the separate fallback continuation path owned by sk-0kq.8 were not reviewed or changed. No open findings in this slice.

An optional scripted documentation lookup was refused by the guard and not retried. Exact refusal: `BLOCKED: Owner action or unclear target: ask the owner through a docket question.` Exact command:

```sh
python3 -c 'from pathlib import Path; launch=Path("skills/dispatch/launch.md").read_text(); queue=Path("skills/dispatch/go-queue.md").read_text().split("### Slots", 1)[1].split("### Hold", 1)[0]; checks=[("grant source", "unexpired entry in `granted`" in queue), ("finishing job mapping", "`resume` (also for `restart`)" in launch), ("slot wait action", "wait for `[docket] Slot granted`, not a hold or owner step" in queue), ("legacy behavior", "older docket keeps its previous pickup and capacity checks" in launch), ("self handoff", "run `docket slot release <ticket>`" in launch and "`start` then asks for a `resume` grant" in launch)]; print(*checks, sep="\n"); assert all(passed for _, passed in checks)' && git diff --check 178f10dbea0a016088b58b4fd1da929d0f98ab14...HEAD && git status --short && git rev-parse HEAD; hc get t335
```

## Final gate

Passing HEAD: `97607a9e252e5f90ba0dd203416bfd3f2e103deb`. Base: `178f10dbea0a016088b58b4fd1da929d0f98ab14`. Earlier commits: `4c99e76`, `6b61468`.

Ran `closeout.py gate sk-sj4` from the main checkout (under `nice -n 19`) with these ordered `--gate` arguments. All four recorded exit **0** in `builds/sk-sj4/gates.json`:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Final output: `check_gate sk-sj4: ok` and `gates fix/sk-sj4-grant-only: ok`. No remaining work on this branch. Nothing pushed or published. Finished gate terminals for coordinator cleanup: `t335`, `t33v`. No child agent sessions or browser checks.
