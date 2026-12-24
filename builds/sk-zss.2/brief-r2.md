# Brief: sk-zss.2

## This build
- Ticket: sk-zss.2
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/zss2-typed-merge on feat/sk-zss.2-typed-merge
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): zss2-typed-merge
- Base: f35b1cf37bee3e612bdf658172aa348388a1b30d
- Report: ~/dev/utils/skills/builds/sk-zss.2/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Dispatch follows the project type:
- **Prototyping:** builds skip the review stage.
- **Typed merges:** when docket allows a merge with a typed reason (`type_personal` or `type_prototyping`), dispatch merges at the head docket allowed. Close-out then leaves one Inbox notice with the text "Merged by the personal rule", the link, the head, and how to revert.
- **Production:** builds still wait for the owner's Approve.


## This round
Continue from your progress note in `builds/sk-zss.2/report.md`. The reboot is over, and your head b9a8697 is intact.

1. Run the merge-approval check and its mutants:
   - `python3 .claude/skills/verify-merge-approval/check.py`
   - `python3 .claude/skills/verify-merge-approval/mutants.py`

   Fix what they find.
2. Complete the Standards, Spec and Risk review against the brief base, and resolve the findings.
3. Check that the close-out notice persists correctly and is retried safely.
4. In `closeout.md`, document the known limit: an owner Approve that lands between `approved` and the merge can produce an extra notice.
5. Record the final gates with `closeout.py gate`. Run it in its own Herdr terminal (`hc run --bg`) and wait on that terminal. Gates:
   - `python3 scripts/check.py`
   - `python3 .claude/skills/verify-merge-approval/check.py`
   - `python3 .claude/skills/verify-merge-approval/mutants.py`
   - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
   - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

   Add any gates for other files you touched.
6. Write the final report.

My address is now t4dx.

## Read first
- `docket show sk-zss.2` in the main checkout, including both notes.
- `docs/specs/merge-types.md`: decisions 3, 4, 10 and 12, and the pack's Flows.
- `skills/dispatch/scripts/closeout.py`:
  - `approved`, `require_approval` and the verdict allowlist (`owner_approved`, `records_only`, near the lines the note names)
  - `publish`
  - `retire`
- `factory/factory.yaml`: the type table, the stages, and the `x-house` blocks. Also `loop_record.py`'s `HEAD_MOVES`.
- `.claude/skills/verify-merge-approval/`: `world.py`, `check.py` and `mutants.py`.
- The installed merge guard: `~/.claude/hooks/merge-approval.py`, read-only, from dotfiles. It already accepts `type_personal` and `type_prototyping`, shaped like `records_only`, since dot-hfs (dotfiles PR 145).
- `docket pull show --help`, and docket's Inbox and notice commands (`docket --help`), for how close-out leaves a notice.


## Tickets
sk-zss.2

## Skills
Use `tdd` at the CLI, with a fake docket and gh and real git:
- `approved` accepts `type_personal` and `type_prototyping` with `approved_at` null, at the pinned head only. It refuses either reason when docket says a different one.
- Retire after a typed merge writes exactly one notice. It writes none for `owner_approved`.
- A prototyping ticket's stage path skips review, and the stage log stays on the graph.
- A production ticket still waits for Approve.

Run `verify-merge-approval` and `verify-factory-stage-log` before committing. Their models must cover the typed reasons and the prototyping path.


## Decisions already made
- Docket decides eligibility. Dispatch never infers the type itself.
- On the first note, which asks about adding correct→review to `HEAD_MOVES`: decide from the spec's decision 10 and justify the choice in the report.
- The live checks in the ticket's How to check are the coordinator's job after merge. They include a form-engine personal build merging without Approve. Don't run them here.


## Scope and boundaries
**Allowed:**
- `closeout.py` and its tests
- `loop_record.py`, if `HEAD_MOVES` changes
- `factory/factory.yaml` and `scripts/check_factory.py`, for the prototyping path
- the verify-merge-approval and verify-factory-stage-log models, checks and mutants
- `skills/dispatch/closeout.md`

**Off limits:** docket, dotfiles and form-engine.

**Running and unmerged siblings:** sk-czw (PR 247) rewrites `closeout.py`'s approval and tip-merge code and `verify-merge-approval`. Its local branch `feat/sk-czw-tip-merge` is about to merge. Merge it into your branch first, as its own commit, so you build on it. The other reviewed but unmerged PRs touch `closeout.py` too; the coordinator resolves those conflicts at publish.

**Recording gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The tests above pass.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts`
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `python3 .claude/skills/verify-merge-approval/mutants.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-zss.2 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/zss2-typed-merge. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
