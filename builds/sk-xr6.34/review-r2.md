# Review: sk-xr6.34 round 2 (head 6c6812b, base main db165e1; coordinator t5c8, 2026-12-21)

Read: the ticket and its contract note, both reports, and the whole `launch.py` diff (813 lines), the three doc changes and the 19 new test names. Gate receipt: seven commands, all exit 0 at 6c6812b, which contains main db165e1.

## Standards
No Critical or Important findings.
- Minor: `send_to_build` returns from the slash-command branch before calling `before_send`, so an enforced send whose message starts with `/` would start a turn with no label and no submitted receipt, and the permit would then be returned as unused. No caller sends a slash prompt through `send_admitted` today (`start` sends a brief pointer, `switch` a continuation sentence).
- Minor: `check_launching` indexes `row['ticket']` and `launches[0]['admission']` on docket's `launching` rows without a shape check; a malformed row raises `KeyError`, not the "unreadable" refusal used elsewhere.
- Minor: `go` now reads `docket capacity` and reconciles a receipt while holding the project lock. That lengthens the hold that sk-xr6.61 is about.
- Permit transitions are a declared table (`PERMIT_STEPS`); contract text from docket PR 471 is quoted at each call it governs.

## Spec
No Critical or Important findings.
- Every start path in the ticket redeems once through `LaunchPermit`: `go`, `start`, `restart`, `resume`, `round` (through `start`), `fallback` both branches, design and after-pick starts, `--self`. Factory runner helpers are the stated exception.
- Record-only is preserved: a grant without `admission` takes `redeem_slot`'s early return (legacy `slot self` for `--self`), `check_tip`, `submit` and the label are no-ops, and `send_to_build` takes the same `hc send` call as before.
- Split `prepare --from` keeps main's after-pick check and does not redeem; `start` redeems. Covered by `test_split_enforced_after_pick_redeems_at_start_not_prepare`.
- The round-1 report's claim that installed docket lacks `slot redeem` is corrected in round 2 against docket 0.1.0.

## Risk
What it touches outside the diff: every launch by every coordinator.
- Safe today because enforcement is off. Checked live: `docket capacity --json` in this repo on 2026-12-21 has no `launching` key and `granted` rows carry no `admission`, so every launch takes the record-only path, which the full dispatch suite (both Python versions) exercises unchanged.
- Not exercised: a real enforced grant against live Herdr. Docket enforcement stays off until docket turns it on; docket-p9m.19.3 (the formal check) waits on this ticket.
- To confirm when enforcement is turned on: a launcher that dies after a successful redeem and before `submit` leaves a receipt with no `cwd` while docket still lists the launch. The next run refuses as unresolved until docket drops the `launching` row and issues a new grant. That is deliberate (docket's contract treats a missing terminal as uncertainty), but it depends on docket ending an unused `launching` row by itself.

Declined to judge: docket's reservation and grant logic; whether `repin` should exist as a separate command (it follows docket's proposal).

Findings: Standards 0/0/3, Spec 0/0/0, Risk 0/0/0 with one thing to confirm at enforcement time. Verdict: publish.
