---
id: sk-em2
title: "house-guard: protect docket owner records in their new home outside .git"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-19
close_reason: "Merged in PR 199: pi house-guard refuses shell and file writes under <data>/docket/records (approvals and other owner records) and keeps refusing legacy paths; test.ts matched to dot-78e. Ancestor deletes follow in sk-d4n."
stage: "end"
---

## For you
Pi builds still can't write docket owner records once docket stores them outside `.git/docket`. Owner records include Go marks, holds, approvals, questions and steps.

## Why now
docket-sh3.7 (branch `feat/docket-sh3.7-owner-records`, not yet pushed) moves the owner records into `<XDG_DATA_HOME>/docket/records/<repo>-<hash>/` (mode 0700). Its `docket guard paths --json` renames `git_common` to `legacy_git_common` and adds `owner_records` (the root) and `owner_record_names`. The docket coordinator (t2j6) is holding sh3.7 until the guards accept the new schema and are installed.

Most of the fix is in dotfiles' `docket-owner.py`, which is routed to the dotfiles coordinator. Pi's house-guard calls that hook for edit and write, so pi gets the hook's fix once it is installed. The skills side is the part house-guard checks on its own:
- `pi/house-guard/check-file.py` shell check: approvals are found only by a `docket/approvals` folder whose base is the git common dir or `.git`, and by the text `docket/approvals`. Under the new layout an approvals folder sits at `<owner_records>/<repo>-<hash>/approvals`, so a shell command that writes there is not refused.

## Touches
- `check-file.py`: also refuse shell writes under the `owner_records` root from `docket guard paths --json`, at least its approvals. Keep refusing the legacy `.git/docket/approvals` paths. Accept both the old and the new schema while docket rolls out.
- `test.ts`: add cases for the new schema next to the legacy ones.
- `live.py`: add a run against the new layout as well as the legacy go mark and approval.

## Leaves alone
The rules for which records an agent may write. docket-owner.py itself belongs to dotfiles.

## How to check
- `node pi/house-guard/test.ts` passes legacy and new-layout cases: a shell write to `<owner_records>/<repo>-<hash>/approvals/...` is refused, a legacy `.git/docket/approvals` write is still refused, and an ordinary file write is allowed.
- `python3 pi/house-guard/live.py` passes with docket-sh3.7's docket and the updated dotfiles hook.
- The gates: `python3 scripts/check.py`; `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`; `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`.

## Risk or cost
Medium. A gap means a build can forge an approval. Fails closed if the guard paths can't be read.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-18 user: Pairs with dotfiles dot-xpw (docket-owner.py accepts the new guard paths schema). t2j8 confirmed today's hook rejects the new key set and its fallback refuses every docket command, so docket-sh3.7 must not be installed before dot-xpw merges and the hooks are reinstalled.
- 2026-12-18 user: dot-xpw merged in dotfiles PR 113 (eb509c5) and is live (hooks dir is the repo file). docket-sh3.7 install now waits only on sk-em2.
