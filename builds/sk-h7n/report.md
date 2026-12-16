# sk-h7n — dispatch work branch

Branch `feat/sk-h7n-work-branch` in `skills-workbranch`, reviewed against `dd1403285e7e746f0142e9d4517c3e847152f2fa`.

- `2e23adbc70a1f8337ad698bbc4d94ff6f2c8e14a` — shared base read, launch, sync, close-out, tests and reference docs.
- `dc5ca48d65b4aa8e721f356ba3f591e27244bf3d` — stale refs, malformed replies, other-repo protection and review tests.

`skills/dispatch/scripts/sync-main.py` owns branch resolution. Publish, captures, existing PRs, approval, retirement, design history and records use the selected base. Launch protects both names and pins new builds to the cached work tip when separate. Fetch origin before preparing. Neither protected branch is pushed. The main checkout stays on the default branch.

## Record copies

The original sync compares dirty or untracked records with incoming blobs, aligns the index and fast-forwards HEAD underneath the live files. “Dropped” means the copy no longer appears as a local change, not that sync deletes it. Advancing that index alone would stage work-branch data on main. Instead, separate-branch sync reports the fetched SHA and identical copies; `records` excludes those same copies from the publish set. It starts with local edits only, so records found only on work are never interpreted as deletions. Files, index and HEAD stay intact; `git status` can still show copies until the batch lands on the default branch. No other worktree is moved.

## For docket

- Run `docket branch --json` in the repo's main checkout, no fetch by docket. Exit 0 with one JSON object, e.g. `{"work_branch":"feat/docket-dnc.37.3-split-desk","default_branch":"main"}`. Both fields required, nonempty strings with valid Git branch names, no duplicate keys. Extra fields ignored. Without a setting, return the default name in both fields.
- Missing origin, default or work branch in cached refs: nonzero with a clear sentence on stderr. Other failures also refuse. Only exit 2 with stderr starting `error: unknown command 'branch'.` falls back to the old default-branch behavior. Confirmed installed response: `error: unknown command 'branch'. Did you mean 'docket graph'?` then usage/help, empty stdout.
- Non-dry sync and close-out fetch/prune before the read and check the tracking tip against the advertised ref. Launch uses cached refs. Publish rechecks before push.

## Standards

Minor duplication of protected-history selection fixed in `closeout.py` (`a.protected`). Existing state tables and transaction boundaries retained. No open findings.

## Spec

Important: a narrow fetch can leave `origin/work` after remote deletion. Reproduced and fixed by checking the advertised ref in `checkout_base`. Malformed duplicate keys now refuse instead of accepting the last value. Red CLI tests preceded implementation; review regressions also failed first. No open findings.

## Risk

Important: an explicit existing build worktree can belong to another repo. `launch.py` now reads that repo's main checkout, not the ticket repo, and the cross-repo refusal test passes. Real Git tests verify merged retirement without feature upstream, refusal of wrong-base PRs, mixed local/identical/remote-only records and unchanged main checkout snapshots. Focused verification: `Ran 13 tests ... OK`. No open findings. Live docket-9fj and GitHub are outside this build; t1fx should check the contract and publish the next docket build after installation.

## Final gate

All commands run sequentially with `nice -n 19`:

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 242 tests in 89.033s, OK.
- `python3 -m unittest discover -s scripts`: Ran 5 tests in 0.155s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 242 tests in 76.069s, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s scripts`: Ran 5 tests in 0.135s, OK.
- Extra run of test_launch, test_closeout and test_sync_main with default-equal JSON instead of the legacy fallback (main or trunk per fixture): Ran 155 tests in 75.829s, OK.

`git diff --check` clean. Main-checkout `docket check`: valid, no errors, warnings for sk-206, sk-etu and sk-te6 claimed with nothing running. No docket writes to the real repo; sk-h7n was open and the brief prohibits writes, so coordinator owns status. No terminals started. No push or PR. Only pre-existing untracked `.pi/` remains.
