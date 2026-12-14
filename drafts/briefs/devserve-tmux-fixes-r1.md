# devserve-tmux fixes, round 1

Review: drafts/reviews/devserve-tmux-r1.md (read it). Fix these, keep tests green (/usr/bin/python3 3.9 and DEVSERVE_INTEGRATION=1), update your report, re-run code-review on the new diff, then print DEVSERVE-TMUX DONE alone on the last line.

Must:
- I1: `up` must not hold the global devserve.lock through the startup wait. Release it after port pick + registry put + tmux launch; wait for the listener without the lock. `down` on a `starting` preview from another shell must work while `up` waits. Add a test.
- I2: Linux must not break on merge. `*.service` entries in main_units: warn and skip (do not fail load_config). `gc` must also find `devserve:v1:` databases that have the ownership comment but no state-file entry (old systemd previews), using the same name + comment checks as today. Tests.
- M1: create the database and set its comment so a cancel cannot leave an uncommented preview DB that blocks the worktree (one transaction, or treat a devserve-named DB with no comment and no state entry as reclaimable by the same worktree's `up`, with care).
- M2: `up` again on a `starting` preview returns its current row (idempotent), not "invalid lifecycle event".
- M3: keep migrate/seed output in the preview log so `devserve logs` shows why a first start failed.

Optional, if cheap: M4 (refresh_base: rename into place without a window where the base is gone), M5 (one bad row does not stop gc).
Drop: M6, M7.
