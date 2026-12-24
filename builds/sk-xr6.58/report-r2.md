# sk-xr6.58 — Parked repo holds

## Changed

Commit `4d6b7784a0a6d38f6e53aa6fd6ae2efc1b574a8e` on `fix/sk-xr6.58-parked-repo-hold`.

- `skills/dispatch/scripts/go-state.py` uses the scoped `parked_holds` map from `docket stalled --json`. Docket already keeps the hold from expiring. Skills reports `{id, parked_repo}` under `ready_to_resume` only after Docket emits boolean `true`. It does not release the hold or query Herdr separately.
- Typed parked holds bypass model-limit inference: a reason beginning with `limit:` cannot create a synthetic stale or resume entry. A duplicate ask that Docket reports still appears in `stale_holds` unchanged.
- `skills/dispatch/go-queue.md` tells coordinators to use the exact checkout path from `docket coordinator --json`, record the hold once without involving the owner, and release it before resuming through the normal queue.

## Evidence

- Installed `docket hold --help` advertises the typed target; `docket coordinator --json` confirmed form-engine was parked. The installed `docket stalled --json` read succeeded but did not contain a live typed parked hold. No real hold or park was changed. Docket's own age and return checks are recorded in `builds/docket-nwi.39/report.md` in the docket checkout.
- Red at the CLI seam: `python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_old_parked_repo_hold_does_not_go_stale`. The ordinary reason already passed with Docket's accounting; the `limit:` reason produced a synthetic stale hold with `limit_cleared: true`. The same command passed after preventing model-limit inference for this typed hold.
- Red at the same seam: `python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_returned_parked_repo_hold_is_ready_to_resume` returned no `ready_to_resume` rather than the expected ticket and checkout. It passed after forwarding Docket's confirmation. The test rejects string `"true"` and makes `hold --list` unavailable to verify that no second read is needed.
- All three focused CLI tests passed (including duplicate-ask preservation). `docket check --json` in the main checkout returned `valid: true`, 0 errors, with existing ticket warnings. `git diff --check db165e140dea7e5c70ac310bcccfe84dcb186aaa...HEAD` was clean.

## Review notes

- **Standards — Ready.** The diff is limited to the board adapter, tests at the existing CLI seam, and one Hold entry. The adapter reads an observation; it does not start another hold lifecycle. No new dependency, suppression, or edits outside scope.
- **Spec — Ready.** Non-expiry and a confirmed return are covered. Skills reads Docket's structured projection, not the hold reason. Docket, the hooks, the legacy board path, and launch tooling are unchanged. No live owner workflow or browser check was run.
- **Risk — Ready.** The additive resume row retains `id` (the field `recheck.py` consumes). The Stop hook reads `stale_holds`, whose existing Docket rows remain intact. The safety fact is tested at the CLI (level 4): only a confirmed return becomes a resume cue, and an existing duplicate-ask diagnostic passes through intact. The typed target requires a Docket version that supports it; no mixed-version rollout was tested.

No build work remains. Publication and ticket close-out belong to the coordinator. No test sessions or previews were started; gate terminal `t5xy` exited.

## Final gate

Herdr terminal `t5xy`, exit 0:

```text
check_gate sk-xr6.58: ok
gates fix/sk-xr6.58-parked-repo-hold: ok
```

`builds/sk-xr6.58/gates.json` records all five exits as 0 at HEAD `4d6b7784a0a6d38f6e53aa6fd6ae2efc1b574a8e`. Closeout recorded tracking base `818a10657465267ff57a506b2e801d77805d2bb3`; the build and diff review used brief base `db165e140dea7e5c70ac310bcccfe84dcb186aaa`.

Gate command from `~/dev/utils/skills` (launched under `nice -n 19`):

```sh
python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.58 \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```
