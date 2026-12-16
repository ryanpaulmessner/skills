# sk-0ji — design rounds

Branch `feat/sk-0ji-design-round`, base `bda95809762ad1b2a73f83937cc6a5a6b1b58e1e`. Commits `6077dc11f5e8856f82525be2b417f2fc3d5c838a` (round lifecycle, tests and skills), `0e340bf43cec9a5087cc7de5ddaa56ec3f908d98` (retirement retry and image proof). No push, PR or merge. Only runtime `.pi/` untracked.

Chose A before implementation. Experience-first: one ticket keeps the owner’s Go, missing design and later pick together. B would hide the real ticket behind a dependency, add an owner record and leave a publishable unlabelled prototype. The CLI boundary now enforces the distinction.

- `launch.py start` accepts the sole Design line `Design round: mockups only` only on all-design tickets. `prepare --self --design round` records the same mode and a report path. No label removal or None. The real change still requires the current pictured pick.
- `closeout.py publish` rejects the recorded round before reading pr.md. No override. Builders leave `.pi/design/TICKET/NAME/FILE.png`, send `[TICKET images]` and wait. Coordinator reviews, commits and pushes only PNGs to pr-assets, returns the pin. Report lists option/change names and ordered `Image: URL` lines. Distinct files per option, even Before.
- `closeout.py retire TICKET --design-round` requires a clean prototype based on main, no PR. Checks same-repo URL form, every ticket, pin ancestry against the advertised origin/pr-assets tip and nonempty regular blobs at the pinned paths. Not an image decoder; visual review stays with coordinator. `--discard-design-branch` explicitly abandons proof only. Cleanup pins the inspected local tip across retries and compare-deletes it. No product commits enter main. File the pictured question, then launch from main in a fresh worktree after the pick.

## Evidence

Red first: three launch tests rejected the new form; three closeout tests failed for absent retirement mode / wrong publish refusal. Review regressions reproduced two unsafe successes before fixes. Focused `-k round`: 9 tests OK. Scratch CLI `test_round_to_publish` used real Git worktrees and bare origin, fake docket/hc/gh: start → prototype commit → refuse unpublished/wrong/missing evidence → retire without PR → open ticket, no terminal/tree/branch → second prepare/start with approved pick and original product contents → publish with Before/After and final SHAs. Synthetic captures; no real forge action.

Fresh interactive pi sessions, same scenario: Go ex-123, design, needs_design/missing, no mockups, free slot. Before 0/5 launched a round; 5/5 did the design pass themselves. After the conditional and exact brief recipe 5/5 launched a round first and waited for a pick before the real build. Neither group dropped labels, wrote None or launched the product prematurely. Read and killed scratch terminals before t1z3 t1z4 t1z5 t1z6 t1z7; after t1zc t1zd t1zf t1zg t1zh. Coordinator owns removal.

## Standards

Ready. No open findings. Existing startup and closeout step plans remain in charge. No new dependencies or tracker changes. Dispatch SKILL.md 9,784/9,800 bytes; brief-template 6,129; launch.md 5,215; closeout.md 8,688; design-pack 5,726; to-tickets 8,886. No contradicting tight-spec line. Declined: none.

## Spec

Ready after one Important fix: `verify_images` could skip a PNG link outside an Image line. Now refuses it before cleanup. No open implementation findings. Declined: live docket-u7y acceptance belongs to the coordinators, not this build.

## Risk

Ready after one Critical fix: `remove_branch` could adopt a reused branch on a stale retire retry. Regression `test_round_retire_cannot_delete_reused_branch` reproduced exit 0, now refuses and preserves the new branch. Level 4 proof: the CLI tests ran real git deletion and checked branch survival. Mockups cannot authorize publication; both self and terminal paths tested. No open findings. Declined: external manual Git operations outside dispatch.

## For docket

Installed `docket ready --help` and `--skill` did not describe needs_design; the latter documented kind design, pinned evidence and the pick verdict. Live skills capacity counted sk-0ji as running, not a labelled design-round observation. Fake coverage: needs_design/missing outside next requires available status and positive remaining; pending refuses. Also supports ordinary unclaimed + next where installed readers lack that pickup. The docket-designdispatch pickup source orders Building before NeedsDesign. No live labelled round observed here, so confirm running vs missing with t1fx on docket-u7y; report any stale missing state to docket. No workaround in go-state. Retirement restores open, keeps Go, releases matching secondary build holds, creates no ask and never closes. Expect missing until coordinator files the question, then pending, then normal eligibility on approval. Real proof and sk-2ig merge acceptance remain with coordinators.

## Final gates

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 224 tests in 86.474s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `docket check`: {"valid":true,"errors":[],"legacy_skipped":28}.
- `git diff --check bda95809762ad1b2a73f83937cc6a5a6b1b58e1e...HEAD`: clean.
