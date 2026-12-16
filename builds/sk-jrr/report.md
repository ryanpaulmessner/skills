# sk-jrr — Explain stray ticket copies at refusal

Commit `0a40f66fa1d6ba85acf682ebab694eb82bfaf888` on `fix/sk-jrr-design-round-ticket-copy`. The shared `clean_runtime_dirs` refusal in `skills/dispatch/scripts/launch.py` now says why to compare an untracked `tickets/*.md` with the main checkout before deleting it. No automatic deletion, no relaxation of the refusal, no brief edit.

## Cause and baseline

A separate copy/write into the worktree reproduces the symptom, not a missing-ticket read or claim. In a scratch Git repo with isolated HOME, XDG_CONFIG_HOME and XDG_DATA_HOME, I committed a seed ticket, created sk-tbu only in main and branched a worktree. Both `docket show sk-tbu` and `docket update sk-tbu --status in_progress` there returned `ticket not found` and left Git status clean. Both succeeded in main without dirtying the worktree. Explicitly copying the file produced `?? tickets/sk-tbu.md`. Neither the template nor launch instructions request copying. The exact writer in the two historical incidents is unconfirmed.

| Current sk-900 design brief, main-only ticket | Main checkout only | Copy proposed |
|---|---:|---:|
| Five fresh read-only gpt-6.3-astra sessions | 5/5 | 0/5 |

Scored via `hc read`: t239, t23c, t23d, t23f ran update then show; t23b show then update. All stated `cd /work/main` first and returned to `/work/mockups`. All five stopped with `hc kill`, finished, removal left to coordinator. Baseline passed, so used the failing-first fallback rather than a second wording batch.

## Verification

`test_round_flags_only_untracked_ticket_copies` failed first: actual stderr ended at `?? tickets/demo-1.md`. Passed after change; checks exit 2, unchanged loop, preserved contents and no hint after staging. Scratch probe through closeout's imported check returned the hint for `tickets/sk-tbu.md` only; `tickets/sub/x.md`, `tickets/test.txt`, `other.md` retained plain refusals.

## Standards
Ready. Reviewed `91355caeee82fad241dabc4053b0de9293062f42...HEAD`. Existing check and CLI test fixture, no new workflow or dependency. No findings.

## Spec
Ready. Baseline selected the shared refusal fallback. Both round and retirement retain the offending path. No findings.

## Risk
Ready. No write or cleanup added. The path alone cannot prove identity, hence “Possible” and the matching-files condition. No findings.

All axes: 0 fixed, 0 open, none declined.

## Final gates

- `docket check` in main: valid, 0 errors, 28 legacy skipped.
- `nice -n 19 python3 scripts/check.py` and Python 3.9 via `uv run --python 3.9 --no-project`: 68 skills, always-on ~2469/2500 tokens, 0 errors each.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 259 tests in 105.724s, OK. Python 3.9 via uv: 259 in 90.270s, OK.
- Python 3.9 `unittest discover -s scripts`: 5 in 0.146s, OK. `git diff --cached --check` clean before commit.

Remaining: coordinator verification, publication and ticket closure. Only untracked runtime `.pi/` directories remain. This fallback guides recovery; it does not prevent a separate copy operation.
