# sk-etu — Resume a parked build

Commit `3bb1f45df7f5815eafd61cd5cc7ccfc785f01aa0` on `fix/sk-etu-another-round`. `git merge main` reported already up to date (main `dd1403285e7e746f0142e9d4517c3e847152f2fa`). No push, PR, child sessions or terminals to remove. No tracked changes left. The pre-existing untracked `.pi/jev-lens.log` remains in the worktree; inspect it before publication or retirement if the clean-tree check objects.

`launch.py round` checks the previous terminal and all ticket labels, verifies the clean branch and worktree, then writes a numbered brief and updates the locked loop. It keeps the original Base SHA for review and records Round HEAD for launch. `fill` and `start` reuse the original build. `launch.md`, `closeout.md` and `recovery.md` describe the command. No change to closeout.py was necessary: the loop has one current Brief and Report.

## For docket

After the updated skill lands, t1fx runs these in the **docket main checkout**. Confirm the hold is still t1fx’s wait on sk-etu, that the dependency has landed and no other wait remains before releasing it. Do not release someone else’s hold. Stop on any refusal.

```bash
D="$HOME/.agents/skills/dispatch/scripts"
docket ready --go --json
docket stalled --json
hc ls --all --label ticket=docket-lqi.16 --json
docket release docket-lqi.16
docket capacity --json
brief=$(python3 "$D/launch.py" round docket-lqi.16)
printf '%s\n' "$brief"
sections=$(mktemp)
awk '/^<<FILL: / {sub(/^<<FILL: /,"## "); sub(/>>$/,""); print $0 "\n"}' "$brief" > "$sections"
"${EDITOR:-vi}" "$sections"
```

Fill every heading using the previous brief and report. Under `## This round` name the merged dependency, ask the builder to merge the base, rework and rerun the gates. Copy the loop’s Design lines exactly unless upgrading None to an approved pick. Do not move the worktree HEAD before `start`.

```bash
python3 "$D/launch.py" fill docket-lqi.16 --from "$sections"
less "$brief"
python3 "$D/launch.py" start docket-lqi.16
```

Expect a new terminal address and the same branch/worktree. Check `hc get` on that address and the current Brief, Report, Round HEAD and Previous terminal in `builds/docket-lqi.16/loop.md`. If `round` succeeded but `start` refused before attempting a launch, correct the prerequisite and retry `start`, not `round`.

## Evidence

The first real-git harness run reproduced `already attempted` on a committed build and failed at the missing `round` command. Further red tests exposed reappearance of the recorded address, adding a newly approved pick, and refusal of the actual `building` + `stale_claim: true` row. The final fixtures use t75’s supplied queue shapes, including inherited Go, a closed dependency, a hold object and stalled `held`. No direct access to docket’s checkout. Focused launcher and publication run: 62 tests OK. The new publish test uses real docket document paths and a local Git remote: `feat/demo:builds/x-1/report-r2.md` contained `verified` and the obsolete report was absent.

## Standards

Reviewed against dd140328. The lifecycle table and pure transition function drive preparation, fill and launch; the existing startup table still drives confirmation. Shared the locked rewrite and approved-design replacement rather than duplicating the history format. No open findings.

## Spec

Corrected the initial assumption about omitted claims after t75 supplied the real rows. A round requires `unclaimed` or `building` with boolean `stale_claim: true`, without a hold, and capacity `next` or an available positive slot count. An absent row refuses with the ticket status. Stopped pickups, owner waits, review and design waits refuse. No weakening of a recorded pick. Real-git tests cover successive rounds, unchanged records on refusal and latest-report publication. No open implementation findings. The live docket-lqi.16 trial belongs to t1fx.

## Risk

Fixed the second-writer risk at start: a returning recorded address blocks even if its name, label and cwd no longer match. The CLI test first accepts a finished address, then simulates it live elsewhere and verifies refusal with a byte-identical loop. Tests also cover secondary ticket labels, dirty/missing/wrong trees, HEAD drift, and revoked approval. The loop lock serializes launcher updates; external Herdr and capacity reads remain snapshots, not reservations. No open Critical or Important findings. Did not judge actual production launch or merge; coordinator only.

## Final gates

All commands ran sequentially under `nice -n 19`:

- `python3 -m unittest discover -s skills/dispatch/scripts`: 242 tests, 98.891s, OK.
- `python3 -m unittest discover -s scripts`: 5 tests, 0.154s, OK (fixture output `filed sk-new: Review source`).
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 242 tests, 101.926s, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s scripts`: 5 tests, 0.149s, OK.

`git diff --check dd140328...HEAD` clean. Main checkout `docket check`: valid, errors [], legacy_skipped 28; warnings `sk-206: claimed, nothing running` and `sk-te6: claimed, nothing running`. Both had pickup `turn_ended`. Coordinator owns publication, live verification and ticket closure.
