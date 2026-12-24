# Brief: sk-xr6.66

## This build
- Ticket: sk-xr6.66
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.66-rate-limit-message on fix/sk-xr6.66-rate-limit-message
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.66-rate-limit-message
- Base: bc7d9a408676549efa7047d61cb4af31eeca9c5f
- Report: ~/dev/utils/skills/builds/sk-xr6.66/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When GitHub refuses a request because a rate limit is used up, dispatch's close-out scripts say so plainly: which limit, when it resets if GitHub says, and the exact command to rerun after it. Today `publish` fails at its last step with a raw `gh` error and the coordinator reruns at once into the same refusal. On 2026-12-21 this happened three times (sk-xr6.55 publish twice, PR 309's `approved` check), while `gh api rate_limit` reported thousands of GraphQL calls left, so the refusal was not the hourly budget that reading shows.


## Read first
- `docket show sk-xr6.66` in the main checkout, including its note about the second case.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: the `output()` helper and every `gh` call in `publish` (the `pull_request` step), `approved`, `retire`; and `skills/dispatch/scripts/sync-main.py`.
- `gh help api` and GitHub's documented rate-limit responses (primary and secondary limits, `retry-after` and `x-ratelimit-reset` headers). Probe with `gh api -i` against a harmless endpoint to see which headers `gh` exposes; do not try to trigger a limit.


## Tickets
sk-xr6.66

## Skills
- Use `tdd` at the CLI seam: `test_closeout.py` with a fake `gh` on `PATH`.
- First test red: the fake `gh pr list` exits 1 with `GraphQL: API rate limit already exceeded for user ID 1.`; `closeout.py publish` prints one line naming the rate limit and the rerun command, and makes no second `gh pr list` call.


## Decisions already made
- Recognise the refusal from `gh`'s error text. Print the reset time only when it can be read from the refusal itself or a header `gh` returns; never from `gh api rate_limit`, which was wrong on 2026-12-21. Otherwise say "wait a few minutes; GitHub did not say when".
- Exit with the same failure code as today. No automatic retry, sleep or loop.
- One helper used by every `gh` call in these scripts, not a message per call site.
- `closeout.md`: one line telling a coordinator to wait, not rerun at once, when it sees this message.


## Scope and boundaries
- **Allowed:** `closeout.py`, `sync-main.py`, a shared helper if needed, their tests, and one line in `skills/dispatch/closeout.md`.
- **Off limits:** docket (its `pull show` reports `unavailable` on its own), the merge guard, `launch.py`.
- **Sibling builds** in `closeout.py`: sk-6us (retire and the worktree sweep), sk-xr6.62 (publish base moves, publishing now), sk-xr6.54 (`approved` attempt marker, publishing now). Keep your diff to the `gh` error path.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The CLI test above passes, plus one where a fake `gh` fails for another reason and the output is unchanged.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.66 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.66-rate-limit-message. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
