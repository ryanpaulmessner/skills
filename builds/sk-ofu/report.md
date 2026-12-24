# sk-ofu — close-out bookkeeping

Branch `feat/sk-ofu-closeout-bookkeeping`, head `af2324ce0d0863b94a45a03231a2086a230acbff`. Four local commits, in order. No publication, real ticket changes or child terminals.

- `60f53e7` — publish carries ticket and managed build files, plus locally changed closed tickets named in output. Committed copies use `~`. Sync accepts only exact or home-scrubbed matches, preserving other edits. Retire commits nothing. The documents commit includes any existing `gates.json`; the live receipt for that exact commit is necessarily written afterward and stays local, not reported as an outstanding copy. `records` remains available.
- `ab59c7f` — `builds/<primary>/evidence/manifest.json`, e.g. `[{"change":"app-1/badge","before":"old.png","after":"new.png","extra":["hover.png"]}]`. Use a filename in evidence or an absolute path, distinct PNG names within each change, or `new` for before. Omit the table from `pr.md`; keep the required Summary and Captured lines for design. Publish checks the selected keys, pushes only listed images after gates, verifies the pin, ancestry and nonempty blobs, and posts the table plus extras. No manifest keeps the manual body path.
- `d187405` — set PR URL holds after posting, without replacing unrelated holds. Release the exact merged URL only after sync and branch verification, before owner-ask preflight.
- `af2324c` — this host returns the complete `docket stalled --json` board, including `unreported`. `go-state.py` filters both board and legacy reports by nonblocking per-ticket publish locks. No docket change; direct `docket stalled` output itself is unchanged.

## Evidence

- Scratch CLI tests with local bare remotes: records/sync and subsequent launch, two-row manifest including extra and `new`, missing selected key, gate failure before picture push, subsequent assets commit, merged vs unrelated hold, and an actual go-state invocation inside a failing gate. During the gate only the other ticket surfaced; after failure both surfaced.
- Additional scratch probe: changed an already tracked in-progress x-3 to closed after its previous publication. Next publish named x-3 and carried `retired at ~/build`, a coordinator message and the prior receipt. Sync printed five `dropped` lines and `synced`, no `kept`.
- Real docket with isolated HOME and XDG config/data: approved in-progress scratch ticket accepted `hold --reason 'Review the pull request' --waits-on URL`; `hold --list --json` keyed it by ticket with `waits_on` equal to the URL. `release` succeeded. Checked the real board schema and read the body of rpmessner/docket PR 66. No real PR mutation or remote publication; GitHub rendering not tested.

## Standards

Ready. Existing plan/step and sync transaction remain in charge; no new dependency. Dispatch SKILL.md 8,470 bytes. Coordinator authorized the shared loop reader and closeout.md step 9; launch.py untouched. No open findings.

## Spec

Ready. Fixed prior report-only and marked-template assumptions, and the hand-written records guidance. Automated tests cover all four parts. No full-suite rerun after merge required by the close-out text for an unchanged base. No open findings.

## Risk

Ready. Important finding fixed: merged `~/` worktrees broke `launch.check_retired` in `test_second_change`. `loop_record.py` now expands Worktree, Brief and Report for both readers. Relaunch, genuine concurrent record edits, gate failures, approval and regate tests passed. Asset pushes are non-forced; a concurrent upstream change requires retry. Verification covers Git objects, not browser rendering. Declined to judge live forge and real owner workflows (outside build permission).

## Final gates

- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 360 tests in 177.338s` / `OK`
- `git diff --check cdb39a6495b28485c0345c34c496b928da5f74f4..HEAD`: clean. Main checkout `docket check`: valid, no errors; unrelated claimed-ticket warnings.

Remaining: coordinator publication and Python 3.9 gate as planned. No preview or Try it (nonvisual). No scratch terminal addresses.
