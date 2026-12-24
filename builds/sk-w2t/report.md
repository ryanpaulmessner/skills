## Summary

- Small brief → one PR-shaped report → coordinator copies it to `pr.md`, removes Review notes and edits before publishing.
- Build → gates for touched paths only. Publish → every gate, including Python 3.9.
- Same-area chores → one ticket and PR when the whole batch stays small. List each under Touches.
- Reference text → one five-rep lookup check. Behavior rules → five fresh sessions before and five after.

## Evidence

Fresh read-only Pi sessions planned the same small guide fix under time pressure:

| Decision | Before | After |
| --- | --- | --- |
| One PR-shaped `report.md` with Review notes | 0/5; all chose long reports | 5/5 |
| Only `check-alpha` for the touched guide | 0/5; all added beta and Python 3.9 | 5/5 |

Lookup checks: 5/5 found the batching limits and Touches heading; 5/5 distinguished reference and behavior trial counts. All 353 dispatch tests passed. No interactive preview: only instructions changed.

## Merge Danger

**Door:** Two-way

**Blast Radius:** Builds

The coordinator must name path gates and mark small briefs. Report paths, round discovery and publication code are unchanged.

## Review notes

- Standards: no findings. Dispatch 8,794/9,000 bytes; descriptions and provenance unchanged.
- Spec: no findings. Per t75, edited `brief-template.md` and kept the normal report path. No flag needed. Risk axis not triggered; no code or shared configuration changes.
- `2206c5aeb428f44095d21a0e2231a25175e0301f`: `python3 scripts/check.py` → 68 skills, ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 353 tests, OK. `git diff --check` clean. Main `docket check` valid; unrelated sk-4wr.8 claim warning.
- Stopped scratch terminals: baseline t28q t28r t28s t28t t28v; after t28w t28x t28y t28z t290; lookups t291 t292 t293 t294 t295.
- Trials simulated build decisions, not live publication. Coordinator review and full publish gates remain.
