# sk-xr6.37 — Phase W tally

## What changed

`skills/dispatch/scripts/loop_record.py tally` now reports all four Phase W measures in text and with `--json`. It matches Runner watches to stage moves, keeps rebuild attempts separate, and audits the last five attempts with any matched watch. Phase 1 still counts ticket files as before. `test_loop_record.py` covers the CLI; `docs/specs/factory-runner.md` names the source for acceptance 12–14. No Runner line or Foreman watcher changes.

### JSON fields for Foreman

| Field | Meaning |
| --- | --- |
| `phase_w.followed_builds` | Continuous attempts watched at every move, from `start → select` through `end`. Disagreed attempts can count as followed. |
| `phase_w.agreed_streak` | Agreed followed attempts since the last disagreement, capped at five as in Foreman. An agreeing partial attempt does not increment it; any matched disagreement resets it. |
| `phase_w.bar_met` | At least ten followed attempts and a streak of five. |
| `phase_w.last5.reviews.entries` | Review entries in the last five watched attempts. |
| `phase_w.last5.reviews.missing_or_repeated_entries` | Missing or repeated entry times, including exits without a timed entry as in Foreman. |
| `phase_w.last5.reviews.same_second_exits` | Review exits in the same second as entry. |
| `phase_w.last5.reviews.violations` | Sum of the two violation counts. |
| `phase_w.last5.events.recovery`, `phase_w.last5.events.fallback`, `phase_w.last5.events.hold` | Event counts over those same attempts. |

`phase_w` and the existing `watch` aggregate are absent when there are no watch rows. Foreman can treat absent Phase W metrics as zero when it switches to `tally --json`.

## Evidence

Ran each CLI test below using `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_loop_record.LoopRecordCliTest.<test>`. Each went red before the corresponding change and green afterward.

| Test | Red | Green |
| --- | --- | --- |
| `test_tally_phase_w_counts_followed_builds_and_resets_streak` | No followed-build line. | Ten fully followed; partial and unwatched excluded. After a complete disagreement and one agreement: 12 followed, streak 1. A later partial disagreement resets it to 0. |
| `test_tally_audits_review_timing_in_last_five_watched_builds` | No review audit line. | Seven entries, three missing/repeated counts, one same-second exit, four violations. The old and unwatched violations are excluded. |
| `test_tally_counts_events_across_last_five_watched_attempts` | No event audit line. | One recovery, one fallback, two holds. A twice-built ticket contributes only its attempt in the window. |
| `test_tally_json_preserves_legacy_fields_and_adds_phase_w_only_with_watches` | CLI rejected `--json`. | Exact JSON for a legacy record and for a watched attempt. |
| `test_tally_matches_same_second_moves_by_stage_index` | With the index/key check removed, a stale watch incorrectly counted one fully followed attempt. | Stale and ambiguous matches cannot complete an attempt. A duplicate agreeing replay cannot erase a disagreement. |

`nice -n 19 env PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_loop_record`: 64 tests, OK. `docket check` in the main checkout returned `valid: true`, no errors, and four pre-existing unpublished-ticket warnings.

## Review notes

- **Standards — Ready.** Read-only aggregation and reporting; no new workflow state or writer. Reviewed the three-file diff against the supplied base and the root and repo `AGENTS.md`. No Critical or Important findings.
- **Spec — Ready.** The four metrics match Foreman's reference rules; the new output does not replace any Phase 1 fields. Foreman's migration and live rollout are outside this build. No Critical or Important findings.
- **Risk — Ready.** The load-bearing fact is that new accounting does not change what unwatched records return or let a stale or duplicate watch create false agreement. The three focused legacy text, JSON, and indexed-watch CLI tests ran against the committed script: three tests, OK (proof level 4). Real live Phase W counts and the Foreman consumer switch were not tested here. No open findings.

## Commit and final gates

Passing HEAD: `e7d9fc8b5425a84c8abad4d8d74502c6b10bfb49`. Worktree clean. No child agents or previews. Herdr gate terminal `t4w0` exited 0. The receipt at `builds/sk-xr6.37/gates.json` in the main checkout records these exact commands in order, all with exit 0:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

```text
check_gate sk-xr6.37: ok
gates feat/sk-xr6.37-tally-phase-w: ok
```

Remaining work: after merge, tell Foreman's coordinator to replace its duplicate rollups using the fields above.
