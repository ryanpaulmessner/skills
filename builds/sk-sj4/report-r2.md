# sk-sj4 — Merge round

Merged the already-fetched `origin/main` (`edec3ad4ae395fd2d75c0f2867f2ed14e18405eb`) into `fix/sk-sj4-grant-only`. Merge commit and passing HEAD: `ffa9e4be6d5f04a32c729f49fb590ff0deb65ab0`. First parent: `66823f906b048fd3406c7cc2da3c02ea29349410`. No fetch, push, publication, or ticket status change.

## Conflict resolutions

| File | Resolution |
| --- | --- |
| `skills/dispatch/go-queue.md` | Kept main's start-granted-first and prepare-while-waiting workflow, including the `prepared: true` check. Updated the no-slot example to match the grant refusal and kept the same rule for design and finishing jobs. |
| `skills/dispatch/launch.md` | Kept main's research send-back and re-report instructions and its `go`-then-`start` recovery. Replaced the obsolete free-capacity text with exact job grants, older-docket compatibility, and explicit `--self` handoff. |
| `skills/dispatch/scripts/launch.py` | Kept main's shared credential-free `build_command` for start, restart and resume. Kept grant admission in `start` for both new terminals and live sends. Automatic merges also retained `review-start`, `round --sent-back` and its retry flag, structured recovery events, and the separate factory `worker` command. |

`test_launch.py` and `test_closeout.py` merged automatically. No test methods were dropped from either parent. The combined Pi resume test keeps both wrong-job rejection and the fresh credential directory checks. `closeout.py` matches the incoming parent exactly.

## Evidence and review

- **Standards — Ready.** The merge uses main's launch wrapper and existing stage lifecycle, without duplicating either. Dispatch diff whitespace check passed. The merge imported two existing end-of-file blank lines in unrelated briefs from main; they were left unchanged.
- **Spec — Ready.** `PYTHONPATH=skills/dispatch/scripts python3 -m unittest -k grant test_launch` passed 23 tests. The new combined test proves `go` prepares but starts nothing without a grant, then `start` succeeds with a matching grant while pickup still says `waiting_for_slot`. Docket capability checks confirmed the installed capacity command exposes `granted` as a list.
- **Risk — Ready.** The same combined test verifies the granted launch still uses main's credential-free environment. `PYTHONPATH=skills/dispatch/scripts python3 -m unittest -k sent_back test_launch` passed 3 tests; the new case proves a denied send leaves the review stage and loop unchanged and a matching grant permits `review → build`. These are real launcher CLI tests against fake docket and Herdr. No live build slot used; docket ranking and the separate fallback continuation change remain outside this merge round. No open Critical or Important findings.
- Main-checkout `docket check`: `valid: true`, no errors, one unrelated epic warning. Worktree clean. No remaining build work. Finished gate terminal for coordinator cleanup: `t3gx`; no child agents or browser checks.

## Final gate

Ran `closeout.py gate sk-sj4` from the main checkout under `nice -n 19`, with these exact ordered `--gate` values:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

All four recorded exit **0** in `builds/sk-sj4/gates.json` at `ffa9e4be6d5f04a32c729f49fb590ff0deb65ab0`, with base `edec3ad4ae395fd2d75c0f2867f2ed14e18405eb` from the local tracking ref. Output: `check_gate sk-sj4: ok` and `gates fix/sk-sj4-grant-only: ok`.
