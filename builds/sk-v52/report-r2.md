# sk-v52 round 2 — merge only

Merged main `70a7b25` into `63cd840` as `d871f16c5682dc187ad572fab3c343e59c7848c8`. Resolved nine conflicts across five files. Compared both parents’ additions: preserved PICKUPS, needs_attention/skipped, owner_ask and all --keep forms alongside finished_epics, the retire line and step 7. Combined board description and expected JSON. SKILL.md merged cleanly with both wake-up rules, 9,729 bytes.

- `python3 -m unittest discover -s skills/dispatch/scripts`: 175 tests in 37.867s, OK (t1p6 exited 0; coordinator removes).
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Staged diff check clean. Main `docket check` valid, existing stale Go warnings sk-8d0 and sk-9ro.5. Commit hook valid with additional existing Go warnings sk-2f2, sk-2f2.2, sk-i4k.

No tracked changes left. No push; ready for coordinator publication.
