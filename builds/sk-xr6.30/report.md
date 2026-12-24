# sk-xr6.30 — Move worktrees named by loop records

## What changed

Commit `90c7f43913b48e36328028300ad2627f629295d9` on `feat/sk-xr6.30-move-recorded`, based on `fb7df03363a56ce4b9170a3a1d6497eb190db33b`. The worktree is clean. Nothing was pushed.

`worktree_sweep.py --move` now previews eligible recorded siblings and lists the files it would rewrite. `--apply --move` moves them with Git and writes the new path while holding the same loop-file lock used by dispatch. An open loop still protects against **removal**. The untracked-file guard is unchanged for sk-xr6.29.

| Stored path | Treatment |
| --- | --- |
| Git registration, `loop.md` | `git worktree move` updates Git; the sweep rewrites `Worktree` in place under `flock` and adds `Moved from`. |
| Current brief | The sweep updates old-worktree path literals, including paths to files within it. Archived briefs and evidence remain historical. |
| Pi session lookup | The sweep relocates matching JSONL files to the new workspace directory and rewrites header `cwd` and same-move `parentSession` links. Session IDs, transcript entries and mtimes stay intact. Sweep and launch share the workspace-directory calculation. |
| Herdr cwd, including earlier attempts | Herdr rows are not changed or removed by the sweep. Live terminals in or under the old tree block migration. Launch and retire recognize the exact recorded old cwd only for finished rows, with their existing ownership checks. |
| Scratch | Finished scratch terminals are found by ticket and `scratch=1`, not by cwd. The retire fixture proves an old-cwd scratch terminal is removed and an unrelated finished terminal under the old path is not. Live scratch cwd is covered by the same sweep guard as other live cwd. |
| Other ticket checkouts, including docket | The sweep reads configured checkouts' `builds/` records and labels external rewrites read-only. Apply keeps the tree if any naming loop is outside the supplied checkout. A linked code checkout can still be moved when its ticket checkout was supplied and owns the loop. |
| Agy workspace URI | Left unchanged. A read-only check for a stored Agy conversation keeps the worktree in both preview and apply. |

## Evidence

- **Red:** the first real-Git CLI fixture expected a recorded open loop to print `would move` and `would rewrite`; it got `kept …: named by an open loop record`. The lifecycle fixtures separately reproduced missing Pi rewrite output and `cannot verify ownership of t1` in retire before those changes.
- **Green:** `(cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_worktree_sweep)` — 13 tests passed. The real `launch.py` found the moved session when no session ID was available from the terminal screen, and restarted with a finished earlier attempt still at the old cwd. The real `closeout.py retire` refused a live row at the old cwd, then accepted the same row when finished and removed the moved fixture. Fixtures use real Git and fake `hc`/docket. Other cases cover the loop lock, live foreground cwd, linked and read-only ticket checkouts, and Agy refusal.
- **Real read-only preview:** `python3 skills/dispatch/scripts/worktree_sweep.py ~/dev/utils/skills --move` returned `Summary: remove=0 move=0 keep=12`. The non-main worktrees were either live or had untracked/ignored files. There were no eligible real moves to print; the fixtures verify the move and rewrite listing. No apply was run against a real checkout.
- `docket check` returned `valid: true` with no errors, plus existing ticket warnings. `git diff --check` passed.

## Review notes

- **Standards:** No open findings. The existing ordered sweep guards still decide Git eligibility; file rewrites are effects in the move adapter. Review base: `fb7df03363a56ce4b9170a3a1d6497eb190db33b`.
- **Spec:** Fixed a gap discovered during review: restart passes the current brief through to the new worker, so rewriting only its `Worktree` field would leave stale commands in its body. The fixture now verifies both. No open code findings. The real preview cannot demonstrate a recorded move until there is an eligible real sibling. Agy compatibility beyond refusing the move was explicitly out of scope.
- **Risk:** The safety check is that an apply must own the loop lock and still see an idle, eligible tree before `git worktree move`; the CLI tests prove both refusals without moving the tree. Finished historical cwd does not grant authority over live rows or descendants. Python errors during a move trigger rollback, but abrupt process or machine loss between Git and record writes is not crash-atomic and was not tested. Real Herdr/Pi state was not mutated. No other open findings.

## Final gate

Herdr terminal `t6h8` exited 0 and remains available for close-out. No Pi test terminals were started. Receipt: `~/dev/utils/skills/builds/sk-xr6.30/gates.json`; passing HEAD `90c7f43913b48e36328028300ad2627f629295d9`.

```text
check_gate sk-xr6.30: ok
gates feat/sk-xr6.30-move-recorded: ok
```

Ran `closeout.py gate sk-xr6.30` from the main checkout under `nice -n 19`, with these `--gate` arguments in order (all exit 0):

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

## Remaining work

Coordinator owns publication. Real migration is a later owner-run step: idle the coordinators and review a fresh `--move` preview before applying.
