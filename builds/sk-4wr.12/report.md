## Summary

`sk-4wr.12` · `be5c4b5643105777c073782191fda8767c1016ff`

```
ask.py pending → global “Pull request read skipped.”
  Git lists a github.com remote → refuse as before
  Git lists none                → continue checking for an existing ask
```

## Evidence

- **Before:** Check 4 refused the build question. Both new CLI cases failed with `refused: Pull request read skipped.` **After:** 12 ask tests passed, including one write across two question calls, a non-GitHub mirror, and refusal with HTTPS origin or SSH upstream. Real bogus-origin `ask.py question` exited 1 with the same refusal; `docket question ls` returned `[]`.
- `docket stalled --help` and `docket --skill` describe unavailable reads, not their cause. Two isolated scratch repos with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME returned identical JSON. Git supplies the distinction. The bogus GitHub repo had no CLI authentication; no live rate limit was induced.

No remote:
```json
{"board":"empty","stale_holds":[],"finished_epics":[],"go_outside_queue":[],"needs_design":[],"needs_attention":[],"skipped_builds":[],"unreported":[],"unreported_reason":null,"tickets":[],"skipped":["Pull request read skipped."]}
```

Origin `https://github.com/nonexistent-sk4wr12/no-such-repository.git`:
```json
{"board":"empty","stale_holds":[],"finished_epics":[],"go_outside_queue":[],"needs_design":[],"needs_attention":[],"skipped_builds":[],"unreported":[],"unreported_reason":null,"tickets":[],"skipped":["Pull request read skipped."]}
```

- Draft trial.md line: **Result: PASS (2026-12-17 15:31 UTC).** With chat t2gj closed, `hc read t2gh` showed `[tf-c0s question] Please ask the owner: Should the offline package use ZIP or tar.gz?` from build t2gk. `docket question ls` changed from `[]` to exactly one open, unanswered question tf-q-1f76d574ecbf8641 for tf-c0s with that wording. Chat stayed finished.
- `trial-evidence/`: start.log, build.log, sender.log, coordinator.log (lines 102, 152–156), result.log and cleanup.log. Removed t2gj, t2gk and t2gh. Space `trforge12` disappeared with its terminals. Filtered terminal and space lists both `[]`; only the recent-folder history remains.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 460 tests in 263.844s, OK. Main `docket check`: valid, 0 errors, 28 legacy skipped; idle claims sk-4wr.8 and sk-d8n. No Try it: internal dispatch lookup, no UI change.

## Merge Danger

**Door:** Two-way. Reverting restores the offline refusal; already-filed questions remain.

**Blast Radius:** Dispatch. Questions, steps and closeout share the lookup. Any GitHub remote, even an unrelated upstream, conservatively preserves the refusal. Git command failures also refuse.

## Review notes

Compared `5a0d6ba07ee5058b490f1136fc49e2f04305bfce...be5c4b5` in-session.

- Standards: 0 findings. Two scoped Python files, no dependencies or new state. `git diff --check` clean.
- Spec: 0 findings. Only the observed global skip can pass without a forge. Ticket-specific skips and other pull failures retain their checks. Trial used this worktree's script.
- Risk: 0 findings. Real CLI proof on both sides: one open question offline, no write with failed GitHub read. Existing lock, hold and reuse order unchanged; concurrent filer test passed. No live authenticated GitHub success or rate-limit test, and no Python 3.9 run (publish gate).

Ready for coordinator publication.