# Brief: sk-xr6.76

## This build
- Ticket: sk-xr6.76
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.76-resume-replay on fix/sk-xr6.76-resume-replay
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.76-resume-replay
- Base: 4ab2ad2f613cb61d29cd84bf83f20599a81c0fa2
- Report: ~/dev/utils/skills/builds/sk-xr6.76/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`instruct.py outcome <ticket> <id> done` can be replayed on a resume already recorded `done`, finishing the stop-hold release a crash interrupted. Today `outcome` writes the `done` note, then calls `release_resumed`; a death between the two leaves the ticket held on `instruction:<stop id>`, and a rerun is refused as `illegal transition done -> done`. Reported 2026-12-22 by the foreman coordinator (fm-0v5.20 fails closed there until this lands).


## This round
Review finding (Important, Spec): the replay only releases when `item.kind == 'resume'`, and `kind` is `resume` only when the note text is exactly `resume <ticket>`. Real owner resumes are not written that way. All six on 2026-12-22 came from docket chat as prose, for example `[instruction c1f0a5b2d55a] Owner (2026-12-22, owner-chat): "resume". Lift the hold placed for the 2026-12-21 21:02 "Stop everything" pause and carry on …`, and `go-state.py` listed them as kind `ordinary`. The first completion releases for any non-stop `done` (`if status == 'done' and not item.address`), so a crash between note and release on one of those would still leave no scripted way out.

- Make the replay apply to the same instructions the first completion releases for: any non-stop instruction (`not item.address`) recorded `done`. `release_resumed`'s own checks (a stop that this completion unbound, no stop binding now, hold waiting on that stop) stay the guard.
- Add a CLI test using a prose resume note like the one above (not `resume <ticket>`): crash before release, replay releases the hold, notes unchanged.
- Keep the existing tests.


## Read first
- `docket show sk-xr6.76` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/instruct.py`: the state table and `step`, `binding_stops`, `check_stops`, `record`, `release_resumed`, `outcome` (~218).
- Its tests (`test_instruct.py` or wherever `instruct.py` is tested; grep).


## Tickets
sk-xr6.76

## Skills
- Use `tdd` at the CLI seam with a fake docket, as the existing instruct tests do.
- First test red: record a resume `done` with the release skipped (simulate the crash, for example by making the first `docket release` fail), so the hold still waits on `instruction:<stop id>`; rerun `outcome … done`; expect exit 0, the hold released, and no new note. Today it exits nonzero with `illegal transition done -> done`.


## Decisions already made
- The replay is a row in the instruction state table (`Done` + `done` → `Done`, effect: complete release), not a special case before the table.
- A replay writes no note and does not check evidence text against the first `done`.
- On a replay for an ordinary instruction that is not a resume, or when the hold is already released, nothing changes and the command exits 0.
- `seen`, `acting` and `paused` on a `done` instruction are still refused. Stop instructions (`item.address`) keep their current path.
- No change to docket, `go-state.py` or `closeout.py`.


## Scope and boundaries
- **Allowed:** `instruct.py`, its tests, a sentence in `skills/dispatch/SKILL.md` → Go queue step 1 if the replay needs saying.
- **Off limits:** docket, `closeout.py`, `launch.py`.
- **Sibling work:** sk-xr6.75 runs beside you in `closeout.py`'s merge sites; no overlap.
- **Load:** desktop load has been around 30. Run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) and wait on it; one full suite at a time; focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The new test goes red on the current head and green after the change; all `test_instruct.py` tests pass.
- These gates pass at the final head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.76 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.76-resume-replay. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
