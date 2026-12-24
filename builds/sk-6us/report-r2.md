# sk-6us — merge round

## Changed

Merged local main `818a10657465267ff57a506b2e801d77805d2bb3` in `64b168c52f77819045e0db60c54d58f0beedf42f`. `bec9451f336c5fa81d8092e3f3de8679e06147c4` updates the last two launch fixtures for the nested path and is the clean, passing HEAD.

- **Targeted retire:** preserves main's existing runtime cleanup (`clean_runtime_dirs`, including `.pi`) and existing verification of local-only tips that are base merges. It still refuses tracked changes, non-runtime untracked files and local commits that are not verified base merges. Before removing the worktree, it now also refuses if another live Herdr terminal uses it or the registration is locked or invalid. A live-terminal refusal leaves both the worktree and branch and does not log retirement. Abandon-retire, runner result reporting, `--waits-on`, the typed-owner notices, gate supervision, and the design archive and `prepare → end` behavior remain main's. The four specified main retirement tests are unchanged.
- **Repo-wide sweep:** remains strict. Any untracked or ignored file, including `.pi`, or any local-only tip keeps a worktree. Migration does not change a path named in a loop record. The scan below found 90 registered legacy worktrees named by loop records (skills 19, docket 71, dotfiles 0); moving those needs a separate change to records/session paths. No real worktree was removed or moved.

## Evidence and review

- **Standards:** reviewed the committed range from the brief's `e6353dda7bd8b56022fedb915a328ed4284c3179`, isolating the ticket's diff from inherited changes with `818a106...HEAD`. Kept retire's lifecycle and branch handling from main, and shared only the Herdr/registration observation with the strict sweep. Removed the obsolete targeted mode in the sweep. No open Critical or Important findings.
- **Spec:** checked `prepare`, `prepare --from`/`go`, linked-code prepare, design pick and fix round, `repin`, start, restart and resume, both harnesses, and the Herdr space label. `prepare` is the only launch path that creates a linked worktree; recoveries, `repin`, fix rounds, brief generation and agy hook install use the selected or recorded path. `test_interruption_after_run_reconciles_even_after_docket_consumes_launching` reads the receipt from the Git common directory and checks that its `cwd` is the nested worktree. Explicit paths and old siblings keep working. `recovery.md` retains main's Interrupted redemption section and the sweep instructions. The first merged run caught only full-name fixture paths still using the old parent (`gate-fail-2.log`); both fixture tests passed after correction. The focused pre-gate run passed 22 tests including the four unchanged retirement cases, separate sweep/retire file policies, live terminal handling, `repin` and legacy lookups. No unresolved contradiction between tests.
- **Risk:** fixture proof (level 4): another terminal's launch or foreground cwd below the worktree blocks deletion, without stopping that terminal; a clean merged fixture is removed and the separate worktree stays. Docket's loop matcher compares the stored path literally with the terminal cwd, and its collision code uses the absolute paths from Git's worktree list and checks the Git common directory. Launch writes the same absolute nested path to the loop and the terminal/receipt. No new basename dependency; `docket-nwi.42` (tilde paths) remains out of scope. The stop hook distinguishes linked worktrees by Git dir versus common dir and uses Herdr role/labels, not the immediate parent directory. No live remove/move or browser check was performed. Manual terminal starts and edits can race the final check: keep coordinators quiescent, refresh remote-tracking refs and preview again before any real sweep.

## Final gate

From the main checkout, in a labelled Herdr terminal:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-6us \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

`t5zr` exited 0: `check_gate sk-6us: ok`, `gates feat/sk-6us-worktrees: ok`. All seven exits are `0` in `builds/sk-6us/gates.json` for `bec9451f336c5fa81d8092e3f3de8679e06147c4`. `t5z0` (first gate attempt) and `t5zr` have both exited. No child agents were started. Publication and any real migration remain with the coordinator.

## Real-machine dry run (read-only snapshot)

`python3 skills/dispatch/scripts/worktree_sweep.py <main-checkout>`; no apply or move flags. Total: **13 proposed removals, 1 proposed move, 126 kept**.

```text
=== ~/dev/utils/skills ===
kept ~/dev/utils/skills: main checkout
kept ~/dev/utils/1fi-research-retire: live Herdr terminal t369
kept ~/dev/utils/6us-worktrees: live Herdr terminal t3wk
kept ~/dev/utils/77o-publish-lock: live Herdr terminal t404
kept ~/dev/utils/cez-home-paths: live Herdr terminal t35r
kept ~/dev/utils/ownercheck: untracked or ignored files
would remove ~/dev/utils/sk-xr6.41-worker-scratch: merged into the remote base
kept ~/dev/utils/sk-xr6.54-approved-attempt-marker: live Herdr terminal t5s9
kept ~/dev/utils/sk-xr6.55-reviewed-not-unreported: live Herdr terminal t5sc
kept ~/dev/utils/sk-xr6.58-parked-repo-hold: live Herdr terminal t5xr
kept ~/dev/utils/sk-xr6.61-checkout-lock-wait: live Herdr terminal t5ty
kept ~/dev/utils/sk-xr6.62-publish-base-moves: live Herdr terminal t5xx
would remove ~/dev/utils/sk-xr6.63-name-limit: merged into the remote base
would remove ~/dev/utils/sk-xr6.64-recovery-states: merged into the remote base
would remove ~/dev/utils/sk-zss.6-publish-review-fail-closed: merged into the remote base
kept ~/dev/utils/xr6-21-research-edge: live Herdr terminal t3vb
kept ~/dev/utils/xr6-23-merge-order: live Herdr terminal t3vd
kept ~/dev/utils/xr6-35-spec-epic-retire: live Herdr terminal t4tw
kept ~/dev/utils/xr6-38-publish-pull-pin: live Herdr terminal t524
kept ~/dev/utils/xr67-runner-spec: live Herdr terminal t30j
Summary: remove=4 move=0 keep=16

=== ~/dev/utils/docket ===
kept ~/dev/utils/docket: main checkout
kept ~/dev/utils/cardgap: uncommitted changes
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
kept ~/dev/utils/docket-e7x.4-updater-build: live Herdr terminal t5xc
kept ~/dev/utils/docket-e8q-mac-menus: live Herdr terminal t5fy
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
would remove ~/dev/utils/docket-mainagain: merged into the remote base
would remove ~/dev/utils/docket-mainsetting: merged into the remote base
kept ~/dev/utils/docket-markedpull: untracked or ignored files
kept ~/dev/utils/docket-narrowwindow: untracked or ignored files
kept ~/dev/utils/docket-nwi.30: live Herdr terminal t5tw
kept ~/dev/utils/docket-nwi.35-consumer-contract: live Herdr terminal t5wy
kept ~/dev/utils/docket-nwi.40-abandon-instruction: live Herdr terminal t5y4
kept ~/dev/utils/docket-nwi.42-tilde-paths: live Herdr terminal t5yq
kept ~/dev/utils/docket-oneneedsyou: untracked or ignored files
kept ~/dev/utils/docket-ownerrecords: untracked or ignored files
kept ~/dev/utils/docket-p9m.19.4: untracked or ignored files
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
kept ~/dev/utils/docket-withdrawn: commits not on any remote branch
kept ~/dev/utils/docket-wordingpass: untracked or ignored files
kept ~/dev/utils/docket-workapproval: untracked or ignored files
kept ~/dev/utils/docket-workbranch: untracked or ignored files
kept ~/dev/utils/docket-workbranch2: untracked or ignored files
kept ~/dev/utils/docket-xg4.37.2: untracked or ignored files
kept ~/dev/utils/docket-xg4.46-new-screen-before: live Herdr terminal t5jr
kept ~/dev/utils/docket-ys4-park-epic: live Herdr terminal t5wh
kept ~/dev/utils/factoryview: untracked or ignored files
kept ~/dev/utils/fitcontext: untracked or ignored files
kept ~/dev/utils/narrowfoot: untracked or ignored files
kept ~/dev/utils/offlineicon: untracked or ignored files
kept ~/dev/utils/openbuild: untracked or ignored files
kept ~/dev/utils/phoneinbox: live Herdr terminal t574
kept ~/dev/utils/pickfailsendback: untracked or ignored files
kept ~/dev/utils/prfitted: live Herdr terminal t3ky
kept ~/dev/utils/slotproof: untracked or ignored files
kept ~/dev/utils/unreadstate: uncommitted changes
Summary: remove=6 move=1 keep=92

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
