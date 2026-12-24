# sk-xr6.66 build report

## Changed

`closeout.py` uses one rate-limit diagnostic for read calls through `output()` and PR writes through `submit()`. It names the limit as far as the refusal allows, gives the shell-quoted close-out command to rerun, and preserves the existing exit code. It makes no extra API call and never retries or sleeps. Other errors keep their existing output. `closeout.md` tells coordinators to wait rather than rerun immediately. `sync-main.py` has no `gh` call to change.

The observed `gh pr list` refusal contains only the GraphQL error text. It now says `wait a few minutes; GitHub did not say when` without guessing that the hourly budget ran out. Both call paths can report timing if the failed process returns it: `Retry-After` seconds, `X-RateLimit-Reset` with evidence the primary budget is exhausted, or an explicit UTC reset in refusal text. The coordinator's harmless `gh api -i /meta` probe confirmed the REST header format on a normal response; the close-out code does not use the probe to infer a reset. No live rate limit was triggered to test this.

## Evidence

- RED: `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_publish_reports_graphql_rate_limit_without_retrying` failed because publish emitted the raw GraphQL message instead of the wait advice and rerun command. The unrelated-403 test passed against the old code.
- GREEN: `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k rate_limit -k secondary_limit -k primary_limit -k reset_in_refusal_text -k preserves_other_github_errors` ran five tests, all passing. The fixture proves the reported failure makes exactly one `gh pr list` call and no separate rate-limit query. PR creation and `approved --pull` cover both subprocess paths and keep exit codes 1 and 2 respectively.

## Review findings

- Standards: No findings. The error formatting is stateless, uses Python 3.9 standard-library APIs, and does not change the close-out state machine.
- Spec: No findings. The brief and the ticket's later note supersede the original suggestion to query `gh api rate_limit`. Checked every direct `gh` call in `closeout.py`; `sync-main.py`, docket, the merge guard, and `launch.py` are unchanged.
- Risk: No blocking findings. Read and write subprocess flows are unchanged on success, and the fake-`gh` tests exercise the exact failure exit paths. Timing depends on what `gh` exposes for the failed request; the live header-on-refusal path was not exercised and is covered by fixtures only.

## Final gate

Commit and passing HEAD: `248e822b8bd240a7bb9a09147d81a2fd7d87d88b`. Review base: `bc7d9a408676549efa7047d61cb4af31eeca9c5f`. Worktree clean. Herdr gate terminal `t613` exited 0:

```text
check_gate sk-xr6.66: ok
gates fix/sk-xr6.66-rate-limit-message: ok
```

`builds/sk-xr6.66/gates.json` records exit 0 for each command, in order:

```sh
python3 scripts/check.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No test sessions or previews. No remaining build work. Publication and any re-gate after merging the newer base belong to the coordinator.
