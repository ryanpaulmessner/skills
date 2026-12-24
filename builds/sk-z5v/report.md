# Build report: sk-z5v

## What changed
- Added `skills/dispatch/scripts/recheck.py` (executable, Python 3.9+ and `python3 -I` safe):
  - Runs `go-state.py` and `docket ready --go --json` for a single repo (`--repo PATH`, default cwd) or all live non-parked repos (`--all`) discovered via `docket coordinator --json` (handling `own` `address`, `covered` `global_address`, and skipping `parked` or non-absolute `global` keys).
  - Extracts `ready_to_resume`, `stale_holds` (excluding cleared limit holds already listed in `ready_to_resume`), and `unclaimed` Go ticket IDs (excluding whitespace/newlines so every wake is strictly single-line).
  - Sends one line via `hc send <address> "[dispatch] recheck: <items>"` (never `--force`, never launches/claims/releases anything).
  - Deduplicates wakes per repo with a locked (`fcntl.flock`), atomically written state file under `$XDG_STATE_HOME/dispatch/recheck/<sha256>.json` (or `--state-dir`). Re-announces only when new `(category, ticket_id)` items appear or the coordinator address changes; clears saved state when the repo has no ready items; preserves saved state and sends nothing when `go-state.py` exits 1 or `hc send` fails.
  - Computes `next_wake` as the earliest future reset time (+1s margin) from active `limit_holds` (`until` or parsed from `reason`) and `~/.local/state/dispatch/limited.json`, capped by `--interval` (default `900` seconds).
  - Supports `--watch` mode for long-lived scheduling: sleeps until `next_wake`, wakes early if `limited.json` changes on disk (e.g. `launch.py reset-limit` or `launch.py hold-limit --until`) or on `SIGHUP`, and exits cleanly on `SIGTERM`/`SIGINT`.
- Added `skills/dispatch/scripts/test_recheck.py` (15 CLI tests using fakes for `go-state`, `docket`, and `hc send`).
- Updated `skills/dispatch/SKILL.md` (**Go queue and wake-ups** table): added the `[dispatch] recheck: <items>` row directing the coordinator to apply **Go queue**, release cleared holds, and act on every `ready_to_resume`, `stale_holds`, and `unclaimed` ID.
- Updated `skills/dispatch/go-queue.md` (**Wake-ups**): noted that `[dispatch] recheck: ...` is a prompt to re-read live state and that `recheck.py` never claims, releases, or launches.

## Scheduling on this host (and dotfiles change)
- `hc` has no scheduled or delayed wake, and `~/.claude/hooks/stalled-go.py` only runs at turn end (an idle coordinator has no turns).
- Sent `[sk-z5v question]` to coordinator `t2j7` proposing the dotfiles systemd user unit; coordinator answered **option 1** and is routing the dotfiles ticket (including a macOS `launchd` equivalent for `work_mac`).
- Exact Linux systemd user unit to install and enable via `~/dev/dotfiles` at `~/.config/systemd/user/dispatch-recheck.service`:

```ini
[Unit]
Description=Wake repo coordinators when held or waiting Go work clears

[Service]
Type=simple
ExecStart=/usr/bin/python3 -I %h/.agents/skills/dispatch/scripts/recheck.py --all --watch --interval 900
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
```

- **Run the watcher by hand for testing**:
  - One-shot check of a single repo (prints JSON summary with `next_wake`):
    ```sh
    python3 ~/dev/utils/skills/skills/dispatch/scripts/recheck.py --repo ~/dev/utils/skills
    ```
  - Foreground watcher for one repo or all live repos (Ctrl-C / `SIGTERM` stops cleanly):
    ```sh
    python3 -I ~/dev/utils/skills/skills/dispatch/scripts/recheck.py --all --watch --interval 900
    ```
    For a short manual probe (e.g. with `launch.py hold-limit <id> <model> --until <+2m>`), pass `--repo <checkout> --watch --interval 60` (or let `limited.json` update wake it within `--poll-step`, default 5s).

## Evidence
- **TDD (RED -> GREEN across 5 slices)** in `skills/dispatch/scripts/test_recheck.py`:
  1. Expired limit hold (`ready_to_resume`) wakes coordinator once (`RED: 0 != 1`, `GREEN: 1 test OK`).
  2. Active limit hold sends nothing; repeat run does not re-announce; state clearing allows later re-announcement (`RED: 2 != 1`, `GREEN: 4 tests OK`).
  3. `stale_holds` and `unclaimed` produce one combined line without duplicating cleared limit holds; shrinking ready set does not re-wake (`RED: 3 failures`, `GREEN: 7 tests OK`).
  4. `go-state` exit 1 sends nothing, reports error without traceback, and preserves state; `hc send` failure does not record announcement; `parked` skips and `covered` wakes `global_address` (`RED: 2 failures`, `GREEN: 10 tests OK`).
  5. `--all` mode, `next_wake` preferring earliest reset time over `--interval`, `--watch` waking on `limited.json` change and exiting 0 on `SIGTERM`, plus `limited.json`-driven `next_wake`, `python3 -I` isolated mode, and coordinator address change (`RED: 3 failures`, `GREEN: 15 tests OK` on both system Python and Python 3.9).
- **Live scratch-terminal end-to-end check**:
  - Started scratch terminal `t2sd` (`hc run --bg --label ticket=sk-z5v --label scratch=1 --name recheck-probe cat`).
  - Ran `recheck.py` twice against real `hc` targeting `t2sd` with a temporary fake repo/go-state/docket: run 1 returned `sent: true` with `[dispatch] recheck: ready_to_resume sk-test-1`; run 2 returned `sent: false` (`line: null`). `hc read --lines 20 t2sd` confirmed one wake line delivered (echoed once by PTY + once by `cat`).
  - Stopped scratch terminal with `hc kill t2sd` (`t2sd finished (killed, signal 1)`).
  - Scratch terminal addresses to retire: `t2sd`.

## Review findings (against `d0b02054d3e03d89a9b1585499d1f3efdccac209`)
- **Standards**: Clean. Python 3.9+ compatible, works under `python3 -I`, matches `SKILL.md` **Wake-ups** table format without colliding with sibling `sk-nz8`. No Critical/Important findings.
- **Spec**: Clean. Covers expired/cleared limit holds (`ready_to_resume`), stale holds (`stale_holds`), released holds and answered questions (`unclaimed`), dedup state file, `go-state` exit 1 error handling, earliest-reset scheduling + fallback interval, read-only wake behavior, and `SKILL.md`/`go-queue.md` updates. No Critical/Important findings.
- **Risk**:
  - Fixed (Important): Added `valid_id()` check in `recheck.py` rejecting ticket IDs containing whitespace or newlines so `hc send` is guaranteed to submit a single line.
  - Verified safe: per-repo `fcntl.flock` lock + atomic temp-dir `Path.replace` state writes; never passes `--force` to `hc send`; `before_sig` captured before `run_pass` in `--watch` so mid-pass `limited.json` updates trigger an immediate recheck; `hc send` failure leaves dedup state untouched so the next pass retries.
  - Open: None.

## Remaining work
- Dotfiles installation and enablement of `~/.config/systemd/user/dispatch-recheck.service` (and macOS `launchd` equivalent on `work_mac`), routed by coordinator `t2j7`.

## Commit and gates
- Branch: `fix/sk-z5v-recheck`
- Passing HEAD: `678d359bacf2d2225c87e2bcc7f36e47a291de80`
- Recorded gates (in order, via `closeout.py gate sk-z5v`):
  1. `python3 scripts/check.py` — passed (`68 skills, always-on ~2469/2500 tokens, 0 errors`)
  2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — passed (`Ran 576 tests in 394.680s`, `OK`)
  3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` — passed
- `closeout.py gate` output:
  ```text
  check_gate sk-z5v: ok
  gates fix/sk-z5v-recheck: ok
  ```
