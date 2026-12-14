# sk-7on — diagnostics verified; live cause unproven

Branch `fix/sk-7on-cleanup-relist`, commit `7d2d7260b8755f4cb4320e008c278d7bd42c99a5` on `fbff4865d80d5ad58c53eacc42c1a4f28db6b019` (PR 12). No push or ticket changes.

`skills/dispatch/scripts/preview-cleanup.py` now reports the failed listing command, status and up to 512 characters of single-line stderr. Strips terminal controls and redacts from common credential assignments, bearer tokens or URLs onward. This is best-effort, not detection of arbitrary secrets. No stdout or ticket response added to the message.

## Reproduction

`python3 -B skills/dispatch/scripts/test_preview_cleanup.py -k relist` with a PATH-only stub: owned and similar-owner previews, successful down, persistent ls failure. Exit 1, no success output, exact calls `ls --json`, `down devserve-a.service --drop-db`, `ls --json`. Other owner preserved.

Before: `Preview cleanup failed; keep the session window: Command '['devserve', 'ls', '--json']' returned non-zero exit status 1.`

After: `Preview cleanup failed; keep the session window: devserve ls --json returned non-zero exit status 1: devserve: registry unavailable [redacted]`

Two diagnostic tests failed against the base script; the malformed re-list safeguard passed already. All three pass now. The tests check the keep-window instruction and nonzero exit, not an actual terminal lifecycle.

## Retry decision

No retry. An isolated runpy fixture ran devserve's `main()` with `ls --json` against a temporary state/config directory while another thread ran 300 real tmux registry `Backend.update` add/remove pairs. Systemd registry and tmux windows stubbed empty, Popen forbidden. All 1,222 reads succeeded (622 one row, 600 empty). Atomic replacement did not expose a broken listing. `ls` returns before flock; the current systemd drop uses `--wait --pipe --collect`. No evidence for a transient read failure; no down/drop repeated.

## Review and gates

- Standards: limited to the dispatch script and its existing subprocess fixture. No devserve changes.
- Spec: reporting verified, including bounded output, malformed JSON, exact ownership and failed closeout. Risk: the original live failure and first-run database removal remain unverified. Do not close the live ticket on this evidence. No real service, preview or DB exercised. No Ryan decision needed for this patch; a live check requires separate authorization.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 21 passed. Same command for `skills/devserve/scripts`: 10 passed, 33 opt-in integration tests skipped.
- `python3 scripts/check.py`: 68 skills, ~2468/2500 tokens, 0 errors. `docket check`: valid. `git diff --check`: clean.
- `node pi/house-guard/test.ts`: exit 1, 32 FAILED before and after, matching known main baseline; no guard diff from main.
