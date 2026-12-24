# sk-4wr.5 — round 2

`ff32adfe652464aeff2ebc44e0c33a55f6934b3e` on `feat/sk-4wr.5-instructions` supersedes the loop persistence decision in round 1 (`dfd25f2`, `6e88064`). No push, PR, tracker changes, child terminals or live interrupts. Working tree has only the pre-existing untracked `.pi/`.

`instruct.py` writes one `[instruction <id> <status>] <evidence>` ticket note per outcome, then verifies a later note with the expected status and evidence. No outcome creates, modifies or needs a loop. Only stop targeting reads the build loop: `new --stop` identifies the round/address, and `stop` rechecks under a shared, nonblocking loop lock before interrupting. Removed the prepare carry-over, legacy Go scan exception and deferred file creation. Updated the coordinator command reference; chat already read status through the CLI.

## Review against 16e5bd69290f576c9dddfe93195929a92f6220df

- Standards: retained `handoff_model.step` for the transitions mapped in round 1. The checkout lock covers the decision, note write and readback. Python 3.9 and isolated imports verified. SKILL.md 8,282 bytes. No open findings.
- Spec: `instruct.py:58,95,173` folds notes in ticket order for status, pending and guards. Resume requires an ordinary instruction later than the stop, with its done note after the stop's done note. Tests cover an earlier completion, a pending resume, and the valid resume for launch and send. Publish and install also resume. No open findings.
- Risk (Important, fixed): round 1 could create an invalid pre-build loop. Real Docket scratch probes below demonstrate no build artifacts and no changes to an existing loop. A fake successful note command that dropped the attempt reproduced an interrupt before readback in round 1; `instruct.py:228` now requires readback first. Test confirms zero interrupts when it fails. No open Critical or Important findings.

## Evidence

- Focused tests initially failed against round 1 (6 failures, 1 error); 12 focused tests passed after the change. Full gates include the subsequent stronger resume-order check.
- Real Docket, temporary Git repo and temporary HOME/XDG config/data, disabled hc: `new` → missed wake → `pending --json` → `outcome acting` → `status` → `outcome done` → `status` → empty pending. `demo-8cl` / `e8833fe1517d` created no `builds/` directory. `demo-23n` / `7d8c6d57c3e7` had a valid coordinator loop; loop bytes and `docket doc show loop --json` were identical before and after. Both `docket check` runs valid, errors `[]`, warning only about the unset global build limit.
- `nice -n 19 python3 scripts/check.py` and `nice -n 19 uv run --python 3.9 --no-project python scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors` each.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 353 tests in 149.726s` / `OK`.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 353 tests in 133.228s` / `OK`.
- `git diff --check 16e5bd69290f576c9dddfe93195929a92f6220df...HEAD` clean. Main checkout `docket check` valid, no errors, 28 legacy skipped, warning sk-7gq claimed without a running build. Commit hook warned sk-g3x has no Go.

No round 2 implementation work remains. No migration for unpublished round 1 loop receipts. The wake limitation is unchanged: no timer; without a wake or turn-end scan the coordinator cannot act until the next one. A timer could bound missed-wake delay, not preempt a busy coordinator. Submission checks still block the next guarded effect independently. Publication and live trial remain with the coordinator.