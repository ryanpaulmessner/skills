# sk-6us build report

## What changed

- `launch.py` puts new builds in `<checkout>-worktrees/<build name>`, using the code checkout when linked. The Herdr space still uses the build name. Resume, restart and fix rounds use `loop.md`'s path, so legacy siblings still work.
- `worktree_sweep.py` previews removals, moves and keeps, with reasons. `--apply` removes only eligible worktrees; add `--move` to migrate clean, idle, published, unmerged siblings not named in a loop record. Nothing was applied or moved on a real repo.
- Normal retire sweeps only its target. It keeps local-only merge tips, untracked or ignored files (including `.pi`), and worktrees in use by other terminals. Explicit design discard still works and checks for live terminals. Recorded worktrees can be removed when merged, but are not relocated.

## Evidence

- Launch RED: `test_launch.LaunchTest.test_prepare` failed because `ticket repo-worktrees/demo-build` did not exist. GREEN: prepare, nested and legacy restart/resume, agy and linked checkout fixtures passed.
- Sweep RED: `test_worktree_sweep` failed because a merged fixture wasn't listed for removal. GREEN: real throwaway Git repos covered dry-run vs apply, tracked and untracked changes, ignored and hidden index files, unpushed commits, foreground cwd below the tree, locked and detached worktrees, main checkout, move and loop exclusion, missing registration, Herdr failure and the linked work branch.
- Retire RED: the prior command removed a build with untracked `.pi` data, an unrelated live terminal, or a local-only merge tip. GREEN: targeted retire protects each, removes a merged fixture without touching a separate merged worktree, and refuses explicit prototype discard if another terminal is in that tree.

## Review

### Standards

Ready; no open Critical or Important findings. The sweep keeps ordered guard decisions in a pure table and Git/Herdr effects outside it. Fixed five test fixtures found by the first full run: linked checkout path, intended `.pi` retention, and assertions that had excluded the new read-only Herdr checks. Review range was pinned to `e6353dda7bd8b56022fedb915a328ed4284c3179`; isolated this build's changes at the fast-forwarded base `82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b`. Upstream commits before that base were not part of this build's review.

### Spec

Ready; no open Critical or Important findings. Legacy lookups, keep rules, dry-run/reporting, migration, and targeted retire are covered. Coordinator-start integration was optional and left alone. Migration of recorded worktrees needs a separate ticket: the scan found **95 registered legacy worktrees named by loop records** across these three repos (skills 21, docket 74, dotfiles 0), before checking whether any would otherwise qualify. No loop or Pi session paths were rewritten.

### Risk

Ready for publication; real application remains an operator step. The safety fact is that a normal remove needs both a fresh clean/idle check and ancestry of the remote base, and branch deletion compares the inspected branch tip and base ref. Verified against real Git fixture mutations and stubbed Herdr launch/foreground cwd observations (proof level 4); the live Herdr dry run also identified the four siblings named by the coordinator. Do not start terminals or edit worktrees during the real run: dispatch locks coordinate factory operations, but a manually started terminal or command can race the last observation. Refresh remote-tracking refs and review a new dry run before applying. No live worktree moves, deletes, or browser checks were performed. The dry run suggests ignored or untracked files are the main cleanup blocker; inspect those rather than broadly deleting them.

## Commits and final gates

- `dc9f84c` — launch layout, sweep, retire integration, tests and docs.
- `9da73a1` — separate cherry-pick of `81919a6` (sk-xr6.24 / PR 269).
- `b61ef8719a200e7bf393d880d8834b6ca60e55de` — fixture updates; final passing HEAD, clean worktree.

Ran from `~/dev/utils/skills`, in order:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-6us \
  --gate 'python3 scripts/check.py' \
  --gate 'node pi/house-guard/test.ts' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts'
```

Final output: `check_gate sk-6us: ok` and `gates feat/sk-6us-worktrees: ok`. All five exit codes are `0` in `builds/sk-6us/gates.json` at the passing HEAD. The first attempt at `9da73a1` failed in the host Python suite; the five named failures are in `gate-fail-1.log`, fixed by `b61ef87`. The commit-time docket check also reported `valid: true` (four pre-existing unmarked-ticket warnings).

## Dry run on this machine

Read-only: `python3 skills/dispatch/scripts/worktree_sweep.py <main-checkout>`. No `--apply` or `--move` on this machine's real checkouts. In total: **7 proposed removals, 3 proposed moves, 136 kept**. The listing is a snapshot, not an approval to apply later.

```text
=== ~/dev/utils/skills ===
kept ~/dev/utils/skills: main checkout
kept ~/dev/utils/0kq8-credit-resume: live Herdr terminal t33q
kept ~/dev/utils/1fi-research-retire: live Herdr terminal t369
kept ~/dev/utils/2vn-queue-records: live Herdr terminal t357
kept ~/dev/utils/6us-worktrees: live Herdr terminal t3wk
kept ~/dev/utils/77o-publish-lock: live Herdr terminal t404
kept ~/dev/utils/c5p-blocked-publish: live Herdr terminal t3ty
kept ~/dev/utils/cez-home-paths: live Herdr terminal t35r
kept ~/dev/utils/czw-tip-merge: live Herdr terminal t312
kept ~/dev/utils/e7g-start-model: live Herdr terminal t35w
kept ~/dev/utils/mk2-hc-wait: live Herdr terminal t3x0
kept ~/dev/utils/ownercheck: untracked or ignored files
kept ~/dev/utils/tyn-sendback-read: live Herdr terminal t373
kept ~/dev/utils/xr6-15-runner-lines: live Herdr terminal t3q2
kept ~/dev/utils/xr6-21-research-edge: live Herdr terminal t3vb
kept ~/dev/utils/xr6-22-reuse-receipt: live Herdr terminal t3sc
kept ~/dev/utils/xr6-23-merge-order: live Herdr terminal t3vd
kept ~/dev/utils/xr6-24-main-tests: untracked or ignored files
kept ~/dev/utils/xr6-25-no-tip-ask: live Herdr terminal t3w1
kept ~/dev/utils/xr6-27-abandoned-records: live Herdr terminal t3xb
kept ~/dev/utils/xr6-28-gate-terminal: live Herdr terminal t43k
kept ~/dev/utils/xr67-runner-spec: live Herdr terminal t30j
kept ~/dev/utils/yrv-grant-queue: live Herdr terminal t3wb
Summary: remove=0 move=0 keep=23

=== ~/dev/utils/docket ===
kept ~/dev/utils/docket: main checkout
kept ~/dev/utils/aligned: untracked or ignored files
kept ~/dev/utils/carrycheck: untracked or ignored files
kept ~/dev/utils/carryproof: untracked or ignored files
kept ~/dev/utils/counted: live Herdr terminal t3s4
kept ~/dev/utils/docket-addmachine: untracked or ignored files
kept ~/dev/utils/docket-advisory: untracked or ignored files
kept ~/dev/utils/docket-aligndrift: untracked or ignored files
kept ~/dev/utils/docket-allgo: untracked or ignored files
kept ~/dev/utils/docket-allpulls: commits not on any remote branch
kept ~/dev/utils/docket-answered: untracked or ignored files
kept ~/dev/utils/docket-approvalcutover: untracked or ignored files
kept ~/dev/utils/docket-approvalrecord: untracked or ignored files
kept ~/dev/utils/docket-approvedwork: untracked or ignored files
would move ~/dev/utils/docket-assets -> ~/dev/utils/docket-worktrees/docket-assets: unmerged, on a remote branch, clean and idle
kept ~/dev/utils/docket-backlogrefusals: untracked or ignored files
kept ~/dev/utils/docket-bakrecord: untracked or ignored files
kept ~/dev/utils/docket-blockedgo: untracked or ignored files
kept ~/dev/utils/docket-boardsections: commits not on any remote branch
kept ~/dev/utils/docket-buildfix: untracked or ignored files
kept ~/dev/utils/docket-colours: untracked or ignored files
kept ~/dev/utils/docket-combo: detached HEAD
kept ~/dev/utils/docket-contextmenus: untracked or ignored files
kept ~/dev/utils/docket-deadcoordinator: untracked or ignored files
kept ~/dev/utils/docket-designapproval: untracked or ignored files
kept ~/dev/utils/docket-designcard: untracked or ignored files
kept ~/dev/utils/docket-designdispatch: untracked or ignored files
kept ~/dev/utils/docket-designgrid: untracked or ignored files
kept ~/dev/utils/docket-designproposal: untracked or ignored files
kept ~/dev/utils/docket-dncclose: untracked or ignored files
kept ~/dev/utils/docket-farcoordinators: untracked or ignored files
kept ~/dev/utils/docket-farpulls: untracked or ignored files
kept ~/dev/utils/docket-fartickets: untracked or ignored files
kept ~/dev/utils/docket-fastpics: untracked or ignored files
kept ~/dev/utils/docket-footerspec: commits not on any remote branch
kept ~/dev/utils/docket-grapharrows: untracked or ignored files
kept ~/dev/utils/docket-graphfit: commits not on any remote branch
kept ~/dev/utils/docket-gridlint: untracked or ignored files
kept ~/dev/utils/docket-holdpull: untracked or ignored files
kept ~/dev/utils/docket-hotfix: untracked or ignored files
kept ~/dev/utils/docket-inreview: untracked or ignored files
kept ~/dev/utils/docket-launchercontract: untracked or ignored files
kept ~/dev/utils/docket-limitflicker: untracked or ignored files
kept ~/dev/utils/docket-localsetup: untracked or ignored files
would remove ~/dev/utils/docket-macchecks: merged into the remote base
kept ~/dev/utils/docket-macdates: untracked or ignored files
kept ~/dev/utils/docket-macfixtures: untracked or ignored files
kept ~/dev/utils/docket-macgreen: untracked or ignored files
would remove ~/dev/utils/docket-macoff: merged into the remote base
kept ~/dev/utils/docket-macreads: untracked or ignored files
kept ~/dev/utils/docket-mactests: untracked or ignored files
kept ~/dev/utils/docket-mactext: untracked or ignored files
would move ~/dev/utils/docket-mainagain -> ~/dev/utils/docket-worktrees/docket-mainagain: unmerged, on a remote branch, clean and idle
would move ~/dev/utils/docket-mainsetting -> ~/dev/utils/docket-worktrees/docket-mainsetting: unmerged, on a remote branch, clean and idle
kept ~/dev/utils/docket-markedpull: untracked or ignored files
kept ~/dev/utils/docket-narrowwindow: untracked or ignored files
kept ~/dev/utils/docket-oneneedsyou: untracked or ignored files
kept ~/dev/utils/docket-ownerrecords: untracked or ignored files
kept ~/dev/utils/docket-pairedviewer: untracked or ignored files
kept ~/dev/utils/docket-parkproject: untracked or ignored files
kept ~/dev/utils/docket-pullimages: untracked or ignored files
kept ~/dev/utils/docket-pullshowdocs: untracked or ignored files
would remove ~/dev/utils/docket-readme4bo: merged into the remote base
would remove ~/dev/utils/docket-readme8i6: merged into the remote base
kept ~/dev/utils/docket-refuseincomplete: untracked or ignored files
kept ~/dev/utils/docket-richsteps: untracked or ignored files
kept ~/dev/utils/docket-rule1spec: commits not on any remote branch
kept ~/dev/utils/docket-scopecard: untracked or ignored files
kept ~/dev/utils/docket-sixanswers: untracked or ignored files
kept ~/dev/utils/docket-split: detached HEAD
kept ~/dev/utils/docket-statusvocab: commits not on any remote branch
kept ~/dev/utils/docket-switchback: untracked or ignored files
kept ~/dev/utils/docket-tabs: untracked or ignored files
kept ~/dev/utils/docket-timelinespec: commits not on any remote branch
kept ~/dev/utils/docket-typehierarchy: untracked or ignored files
kept ~/dev/utils/docket-visualsystem: commits not on any remote branch
kept ~/dev/utils/docket-withdrawn: untracked or ignored files
kept ~/dev/utils/docket-wordingpass: untracked or ignored files
kept ~/dev/utils/docket-workapproval: untracked or ignored files
kept ~/dev/utils/docket-workbranch: untracked or ignored files
kept ~/dev/utils/docket-workbranch2: untracked or ignored files
kept ~/dev/utils/footerline: untracked or ignored files
kept ~/dev/utils/graphbig: untracked or ignored files
kept ~/dev/utils/holdmark: untracked or ignored files
kept ~/dev/utils/idfont: untracked or ignored files
kept ~/dev/utils/ledger: untracked or ignored files
kept ~/dev/utils/mapledger: untracked or ignored files
kept ~/dev/utils/mergetypes: untracked or ignored files
kept ~/dev/utils/needsyou: untracked or ignored files
kept ~/dev/utils/noforeman: untracked or ignored files
kept ~/dev/utils/phoneinbox: untracked or ignored files
kept ~/dev/utils/pickfailsendback: untracked or ignored files
kept ~/dev/utils/prfitted: live Herdr terminal t3ky
kept ~/dev/utils/prqueue: untracked or ignored files
kept ~/dev/utils/quietbars: untracked or ignored files
kept ~/dev/utils/ruledlist: untracked or ignored files
kept ~/dev/utils/showdone: untracked or ignored files
kept ~/dev/utils/slotproof: untracked or ignored files
kept ~/dev/utils/statusvocab: untracked or ignored files
kept ~/dev/utils/topbar: untracked or ignored files
kept ~/dev/utils/writelock: live Herdr terminal t43j
kept ~/dev/utils/xsbedge: untracked or ignored files
Summary: remove=4 move=3 keep=95

=== ~/dev/dotfiles ===
kept ~/dev/dotfiles: main checkout
kept ~/dev/dotfiles-backup: untracked or ignored files
kept ~/dev/dotfiles-blueprint: untracked or ignored files
would remove ~/dev/dotfiles-devserve: merged into the remote base
kept ~/dev/dotfiles-docket: untracked or ignored files
kept ~/dev/dotfiles-herdrcfg: untracked or ignored files
would remove ~/dev/dotfiles-hook: merged into the remote base
kept ~/dev/dotfiles-mergeguard: untracked or ignored files
kept ~/dev/dotfiles-mergerule: untracked or ignored files
kept ~/dev/dotfiles-nvimlock: untracked or ignored files
kept ~/dev/dotfiles-pgrole: untracked or ignored files
kept ~/dev/dotfiles-prune-docs: untracked or ignored files
kept ~/dev/dotfiles-prune-inventory: untracked or ignored files
kept ~/dev/dotfiles-prune-nvim: untracked or ignored files
kept ~/dev/dotfiles-prune-omarchy: untracked or ignored files
kept ~/dev/dotfiles-prune-tmux: untracked or ignored files
kept ~/dev/dotfiles-prune-wsl: untracked or ignored files
kept ~/dev/dotfiles-pushtests: Git operation in progress
would remove ~/dev/dotfiles-readme: merged into the remote base
kept ~/dev/dotfiles-small: untracked or ignored files
kept ~/dev/dotfiles-theme: untracked or ignored files
Summary: remove=3 move=0 keep=18
```

No child terminals were started. Publication and any real migration are left to the coordinator.
