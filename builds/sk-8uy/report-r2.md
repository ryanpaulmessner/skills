# Report: sk-8uy, round 2

The coordinator wrote this report. Build t2sq finished the round, committed it and recorded passing checks, then hit the Antigravity quota (`Individual quota reached`, resets 3:32 PM) before it could write the report.

## Changed (235b4e1)
- `skills/to-tickets/SKILL.md` §0: the `Spec:` decision ticket becomes the epic on approval: `$TICKETS update <spec-id> --type epic`, with `--title` to drop the `Spec:` prefix if needed. Every build ticket is filed as its child with `--parent <spec-id>`. No separate epic is made and nothing is closed.
- `skills/to-tickets/SKILL.md` §6: confirm the spec ticket is now the open epic with all build tickets as its children, and leave it open.
- The untracked `.pi/` folder was removed.

## Evidence
Five read-only Pi sessions ran the hand-back scenario on the round-2 text (t2tv, t2tw, t2tx, t2ty and t2tz, all `scratch=1` and finished). All five ran `docket update app-42 --type epic`, then filed the slices with `docket new … --parent app-42`. None closed the spec ticket or made a second epic. One also retitled the epic with `--title`, which is allowed.

## Gates
Recorded with `closeout.py gate sk-8uy` at 235b4e156a8314e4d1781b97ed6602439a3a43e1:
- `python3 scripts/check.py`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
