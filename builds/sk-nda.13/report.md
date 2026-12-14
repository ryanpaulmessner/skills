# sk-nda.13 — dispatch closeout rounds

Branch `fix/sk-nda.13-closeout-rounds`, base `4e8857a1147599d34dfdd60e1f402cd351f16fa0`. Commits `d7000c55e7bb7d3e8e733c1b09182d4482992378` and `146f256e175d36baecbea83212662dc667a8fe33`. Only `.pi/` untracked, as at start. No terminals started, no publication.

`launch.py` reuses docket's loop path after retirement, requests brief and report independently, and requires unclaimed primary pickup as well as capacity. Held tickets get a `docket release` diagnostic before launch. `closeout.py` reads the last Report field, confines it to the ticket folder and a valid report name, uses docket's pr path and merges with a conventional subject. Updated launch.md and closeout.md. Rewrite pr.md for each change; prepare doesn't erase it.

## Evidence

Red before implementation: real docket rejected `builds/x-1/loop-r2.md` as not a document layout path; publish refused `unexpected report path`; the commit-msg hook stopped merge (`Not committing merge`); held and absent pickups both returned 0 instead of 2. Scratch probe also confirmed indexed pr-r2.md is invalid. Docket checks indexed files, so the integration test stages all generated builds before validation.

Green: temporary repos with a bare origin and fake gh/hc/devserve. Real docket doc paths and check for both fix and second-change flows. Published and retired report-r2.md without copying stale report.md. After a fix, the next prepare selected brief-r2.md and report-r3.md. A second build reused loop.md and pr.md, then a self prepare replaced loop.md. Hook accepted `chore(x-1): merge main into feat/demo`.

## Review against base

- Standards: no findings. Existing startup and closeout state machines unchanged. Only six allowed files changed.
- Spec: no implementation gaps found. External acceptance below excluded from this build.
- Risk: closed a coverage gap for interruption between worktree and branch removal and for divergent brief/report numbering in the second commit. `test_retirement_stopped_before_branch_removal` proves the loop survives; `test_fix_round` proves independent paths. Invalid/nested reports rejected. No open Critical or Important findings. Existing invalid suffixed loop/pr files are not migrated. No changes to managed folders or sync-main.py.

## Final gate

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 120 tests in 28.473s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2470/2500 tokens, 0 errors.
- Main checkout `docket check`: valid true, errors [], warnings stale go marks sk-8d0 and sk-9ro.5, sk-nda.12 claimed with nothing running.
- `git diff --check 4e8857a1147599d34dfdd60e1f402cd351f16fa0...HEAD`: clean.

## Remaining

Coordinator owns publication and ticket close. The ticket's live dotfiles fix-round acceptance remains outstanding; no contact with dotfiles per brief. No browser work. To repeat the scratch checks run the unittest command above.

## Guard refusals

Both commands below received `BLOCKED: Owner action or unclear target: ask the owner through a docket question.` No retry of owner actions. Used the existing ready JSON contract and fake pickup rows instead. No decision needed.

```sh
d=$(mktemp -d); cd "$d" && git init -q && docket init --prefix zz; t=$(docket new test | python3 -c 'import json,sys;print(json.load(sys.stdin)["id"])'); mkdir -p builds/$t; touch builds/$t/report.md; for k in report loop pr; do docket doc path $k $t; docket doc path $k $t --next; done; docket go $t --owner; docket ready --go --json; docket hold $t --reason testing; docket ready --go --json
hc send t75 '[sk-nda.13 question] Optional scratch pickup probe blocked. BLOCKED: Owner action or unclear target: ask the owner through a docket question. Command: d=$(mktemp -d); cd "$d" && git init -q && docket init --prefix zz; t=$(docket new test | python3 -c '\''import json,sys;print(json.load(sys.stdin)["id"])'\''); mkdir -p builds/$t; touch builds/$t/report.md; for k in report loop pr; do docket doc path $k $t; docket doc path $k $t --next; done; docket go $t --owner; docket ready --go --json; docket hold $t --reason testing; docket ready --go --json. No retry of owner actions needed; using offline doc paths and read-only ready data only.'
```
