# sk-xr6.34 — Redeem dispatch grants before starting turns

## Changed

- `skills/dispatch/scripts/launch.py` now redeems the exact current grant for `go`, `start`, `restart`, `resume`, design and after-pick starts, fix rounds and model step-ups, provider fallback, and `--self`. A Docket refusal starts nothing. Record-only grants still use the legacy flow. Tip-merge send-backs already call `launch.py round`, so `closeout.py` needed no change. Factory runner helpers are deliberately unchanged: they are children of an already admitted build, not ranked ticket starts.
- Fresh worktrees use the returned tip. A prepared stale worktree refuses without moving HEAD and points to `launch.py repin <ticket>`. `repin` fast-forwards only a clean, unlaunched worktree still at its recorded base, then updates the brief and loop. Finishing an existing build preserves its HEAD. The last review fix rechecks that the job still matches after filling the brief.
- A local receipt and `docket.launch=<id>` let a retry reconcile the same grant before or after Herdr starts, even after Docket consumes the `launching` entry. A live fix is labelled before its prompt; an enforced fallback for a stopped Pi session starts with the continuation rather than sending it separately. Launches with uncertain results retain the reservation. Dispatch returns an unused reservation only when it knows it never submitted a start. `launch.md`, `recovery.md`, and `models.md` document these paths.

## Evidence

- Scratch Docket probe at PR #471 merge `28856c2b9b465fa353fcc70967f96dc64131ffdf`: numeric `admission.id`; normal redemption returned `state=launching` and `launch.admission.tip`; capacity exposed the same identity under `launching`; a proved no-start returned `state=waiting`; checked self returned `state=running`, `job=self`, and top-level `admission`. Used an isolated repo and fake Herdr/forge. The scratch checkout and target were removed; no real grant or enforcement flag changed.
- RED: the original CLI spawned despite an enforced redeem refusal, omitted the Herdr label, and started from a stale prepared tip. The final race regression also went RED: editing the Design fill during redemption started a mockup round on a `new` grant. GREEN: 18 focused launch tests passed on the corrected code, plus all five Herdr argv inventory tests. Tests use real Git and fake Docket/Herdr. They cover concurrent starts, wrong/lapsed grants, changed target and overlapping PR refusals, interrupted new and live fix launches before and after submission, checked self retry, and `repin` success and refusals.
- `docket check` in the main checkout: valid, no errors, existing ticket warnings. `git diff --check 498a41ffc0e6eb25a355b615c928dbaaec40a7c2...HEAD` passed. No browser check was required.

## Review notes

- **Standards — ready.** The permit transitions keep checked, submitted and acknowledged separate from Docket's slot machine. Fixed the dynamic label argv spread flagged by the Herdr inventory after merging cached main. No stage transitions or approval rules changed; the factory model and mutants passed unchanged.
- **Spec — ready.** Fixed the job change between the early `go` redemption and the filled brief. Checked all ticket-start paths; helper children are the agreed exception. No Docket grant or reservation policy changes.
- **Risk — ready.** Level 4 evidence: independent launcher processes contended on the same checkout and produced one redemption and one Herdr run. Killing a launcher after redemption without evidence did not release or start it; killing after a run or live send reconciled the original identity without resubmitting. A lost or unadvanced live turn intentionally remains unresolved. Real production Herdr launches and enabling Docket enforcement were not exercised; the installed Docket does not yet have `slot redeem`. The real CLI protocol was verified at the pinned scratch revision above.

## Final gate

Passing HEAD: `61d124427f98eefe7a47cd71ea62096a797d04d7`. Feature commits: `b1f715d` (redemption), `2ac8939` (authorized merge of cached main `82a711f`), `3340a1b` (Herdr argv coverage), `61d1244` (recheck the redeemed job). Worktree clean; nothing pushed.

Recorded commands, each exit 0 in `builds/sk-xr6.34/gates.json`, in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
python3 .claude/skills/verify-merge-approval/check.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
```

`t55z` ran `closeout.py gate` with those commands and exited 0:

```text
check_gate sk-xr6.34: ok
gates feat/sk-xr6.34-grant-redeem: ok
```

Command terminals: `t54t` (scratch build), `t55j` (focused preflight), `t55t` (superseded gate stopped after the race was found), `t55z` (final gate). All exited; no interactive test sessions started. Publication belongs to the coordinator.
