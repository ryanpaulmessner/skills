# Report: sk-kq3

Status: complete. A `--self` build can now be briefed onto a new harness or model and started in place.

## What changed

Interface: `launch.py brief <ticket> --from <fills> [--model <provider/model|agy:model>]`, then the existing `launch.py start <ticket>`.

Why not `go --from` on the existing loop: `go` also requires `--name` and `--branch`, and it claims the ticket again. A separate `brief` step needs no repeated flags. It also leaves a normal, retryable state: if `start` refuses after `brief`, a plain `start` retry works. The adopted state is persisted in the loop, so no flag has to be passed to `start`.

- `brief` (`adopt()`): refuses a non-`--self` loop, a design-round build, an existing report or brief, and any live terminal in the worktree (`available()`). It renders the brief from the template and the fills, appends a `## Worktree state` section (the coordinator's commits and edits exist; review before building on them), and writes the brief with `open('x')`. Under the loop lock it removes `Author: coordinator` and adds `Harness`, `Model`, `Brief`, `Report`, `Fix rounds`, `Model policy` (if no `--model`) and `Adopted HEAD` (the worktree HEAD at conversion). The worktree is not touched.
- `start`: reads `Adopted HEAD` from the raw loop text (same pattern as `Coordinator scope`, so `loop_record.py` is untouched). An adopted build may be claimed `building` with `stale_claim` (what `go --self` leaves) and uses the resume-style capacity rule. HEAD is checked against `Adopted HEAD` instead of `Base SHA`. The brief's Design must match `loop.md` and is not re-recorded.
- `prepared()`: the `brief` event accepts only a `--self` loop, and its brief path comes from docket. The plain-`--self` refusal (`coordinator change: no build brief`) is unchanged.
- Docs: one line each in `launch.md` and `recovery.md`.
- Not touched: `model_fallback.py`, `restart`'s model choice, `launch.py` model selection, `loop_record.py`, `recheck.py`.

## Evidence

Tests written first (red: `invalid choice: 'brief'`), then green:

- `test_brief_turns_self_build_into_a_started_build_in_place`: a `--self` loop with one commit and one uncommitted edit. Checks the `hc run` argv (`pi --model anthropic/claude-haiku-5-5`), `--cwd` = the worktree, `herdr.space=demo-build`, the loop has Harness/Model/Brief/Report and no `Author: coordinator`, and HEAD, `git status` and `git diff` are unchanged.
- `test_plain_self_build_still_refuses_start`: `coordinator change: no build brief`, no `hc run`.
- `test_brief_refuses_while_a_terminal_runs_in_the_worktree`: `worktree in use`, loop bytes and brief unchanged.
- `test_brief_refuses_a_build_that_was_not_self`: `not a --self build`, loop bytes unchanged.

Gates (closeout record, HEAD `31c6548`, `closeout.py gate sk-kq3` exit 0, `check_gate sk-kq3: ok`, `gates fix/sk-kq3-self-harness: ok`):

- `python3 scripts/check.py`: 68 skills, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 598 tests, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 598 tests, OK.

Commit: `31c6548 feat(dispatch): brief a --self build so start can move it to a new model (sk-kq3)` on `fix/sk-kq3-self-harness`. Diff against `420a309`: 4 files, +124 −6.

## Review notes

- Standards: the diff follows `launch.py` patterns (`prepared` lock, `rewrite`, `document`, `available`, `render`). The one long `wip` line is in line with the file. No cruft.
- Spec: all four listed tests pass. The `brief` interface is the smaller option. The worktree-state note is in the brief.
- Risk, persistence and wire formats: `loop.md` gains `Adopted HEAD` plus the fields a non-self `prepare` already writes. Docket treats unknown loop lines as `unknown` (sk-kq3's own loop already has `Harness` there), so this is tolerated. Writes stay under the existing `flock`. No public API or shared config changes.
- Risk, concurrency: `adopt` and `start` each take the loop lock separately, as `go` already does between `prepare` and `start`. A HEAD change between them is refused by `start`.
- Open, by design: `restart` refuses an adopted build whose HEAD has moved past `Base SHA` (restart stays for untouched builds only, per recovery.md). `resume` of an adopted build with a dirty tree is refused by the existing clean-tree rule.
- Open, unverified: the fake `hc`/`docket` tests cover the new paths. I did not run a live launch against real `hc`, `docket` or `pi`, and did not check how docket's own `doc check` treats `Adopted HEAD`. I have not converted any real stalled build.

## Remaining work

None in this ticket. Next for the coordinator: convert the six stalled builds (`launch.py brief <ticket> --from <fills> --model anthropic/claude-haiku-5-5`, then `start`). Consider filing a docket ticket for a live check of `brief` on one build, plus whether docket should project `Adopted HEAD`.

## Try it

None: no user-facing change. Browser checks: none. No preview or walkthrough.

## Process notes

- No child agents or test sessions were started. Nothing to `hc kill`.
- Once during the commit, git reported a transient `index.lock` in `~/dev/utils/skills/.git/worktrees/self-harness/`. No git process was running and the file was gone on retry. I did not remove it.
- Untracked `.pi/` in the worktree was left alone and not committed.
