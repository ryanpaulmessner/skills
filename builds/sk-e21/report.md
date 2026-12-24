# sk-e21 — scoped coordinators

`coordinator-start <repo> --scope <top-level epic id>` sets `role=coordinator` and `scope=<epic>`. The window can use `--headless --json` (reply `{"address":"t9"}`), `--resume-from <address>` with headless, or `--focus [--expect <address>]` with the app. The tab is `coordinator <epic id>`. It checks the ID and `docket show` in the main checkout, isolates live lookup and recovery by scope, and rejects `--pair` and `--global` with scope. No real coordinator started.

## Changes

- `44a6c6b0dc147bb82cea524b8a3a2110695073db` starts and recovers by scope. Orient groups coverage and history by scope, including repo fallback.
- `d01468439b9711d6b74a080f98f5c709751ef54c` scopes the Go board, pending instructions, legacy reads and build launch. Prepare checks every ticket by parent chain, including blocked siblings. Start checks scope, capacity and pickup under the checkout lock through `hc run` or send, releasing before confirmation. Scoped builds carry both ticket and scope. Only scoped preparations write `Coordinator scope` in loop.md so a lost label cannot silently widen a prepared launch.

## Evidence

- Scratch Git checkout, isolated HOME, XDG_CONFIG_HOME and XDG_DATA_HOME, installed Docket: approved epics xx-lnp and xx-376 and both children. Approving the epics alone left the existing backlog children deferred. With direct approvals, both `ready --go --json` and `stalled --json` returned only xx-lnp.1 for `--scope xx-lnp` and only xx-376.1 for `--scope xx-376`. `--scope repo` returned both with no initiative coordinator. With fake hc reporting a reachable xx-lnp coordinator, both repo reads returned only xx-376.1. Pickup/accounted was `waiting_for_slot` (`limit_unset`); board empty, PR read skipped. An unreadable own terminal gave `go-state.py` exit 1, not empty. `docket doc show loop` parsed the scoped scratch record as `prepared`, preserving the extra field in `unknown`.
- CLI red → green: initially unrecognized flag, missing scoped reads, accepted mixed tickets, missing lock and scope labels, and a lost label widening a launch. The registration fake probes the real file lock from the subprocess on scope, capacity, ready and run. Updated the launch/closeout fakes for the coordinator get; isolated the no-session publish test.
- Orient lookup **5/5**: all five identified t1 repo, t2 dm-a Maps, and dm-b Books covered by t1. Scratch terminals stopped with hc kill: t2ch, t2cj, t2ck, t2cm, t2cn. Removal left to coordinator.

## Review notes against 1d7e40d8faa7ea9680163ce7c00b5f555e2f613b

- **Standards:** no open findings. Scope filters feed the existing lifecycle and pairing logic. Kept Python 3.9-compatible syntax; minimum-version run left to publication per brief.
- **Spec:** no open Critical or Important findings. Fixed the prepare-to-start label-loss case. Current Docket supplies the board in `stalled`; the legacy reconstruction scopes both ready reads too. No extra ready query on the modern fast path. No-scope Docket calls and output stay unchanged absent live initiative coordinators. No real scoped session or window exercised by design.
- **Risk:** level 4, registration lock and scope-change CLI tests plus scratch Docket wire-format probes. `Ran 11 tests ... OK` for `-k scope`. Checkout lock covers cooperating launches, not external Herdr changes. Docket considers a live label without a reachable foreground agent uncovered (observed with fake hc); launch conservatively refuses a live labelled peer’s initiative per brief. Restore or clear such a stale role before dispatch. Duplicate scope falls back to repo. No shared config or hook changes.

## Handoff

For dot-zng: preserve HC_TERMINAL_ID when invoking `go-state.py` from the main checkout. Read unchanged `stale_holds`, `unreported`, `pending_instructions` and other board arrays; exit 1 means unknown. The hook’s independent `docket stalled` read must apply the same scope before selecting `tickets[].accounted.kind == stalled`. `recorded-asks.py` reads open questions directly: match their ticket ancestry to the session scope, not all repo question IDs. Go-state does not emit question IDs or a scope key. No remaining skills changes planned. Publication, integration with the window and dotfiles checks belong to coordinators.

## Final gates

- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 413 tests in 230.496s` — `OK`
- `git diff 1d7e40d8faa7ea9680163ce7c00b5f555e2f613b...HEAD --check`: clean. Main checkout `docket check`: `{"valid":true,"errors":[],"legacy_skipped":28}`. Only pre-existing untracked `.pi/` remains in this worktree.
