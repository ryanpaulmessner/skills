## Summary

```text
stop → re-scope hold with stop ID and “resume <ticket>” chat instruction
interrupt confirmed → keep hold and block submission
resume recorded done → release only the matching re-scope hold
```

Docket has no instruction wait target. Omitting `--waits-on` keeps Go without creating an owner step. Both go-state paths recognize the hold even after the stop itself reaches done.

## Evidence

- **Before:** The CLI regression found `waits_on: owner` and no resume prompt. Both board paths reported 90-minute stop holds as stale, before and after interrupt confirmation.
- **After:** CLI tests with fake Docket and Herdr verify submission stays blocked through resume acting, resume done releases the matching hold, and a replacement survives. Both board paths distinguish an unresumed stop from unrelated or resumed holds.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 463 tests in 271.269s, OK. Main checkout `docket check`: valid, no errors, 28 legacy skipped.
- No Try it: dispatch bookkeeping only. No live owner records or test terminals created.

Captured: 721ab7831b26e94db1c8cfa354014914b99b7b37 00da7ecb492aca90e27dfd788b1ca8a93f929ecf

## Merge Danger

**Door:** two-way

Reverting leaves existing re-scope holds in place; release those manually on resume.

**Blast Radius:** dispatch

## Review notes

- Standards: No blocking findings. The existing handoff machine still gates transitions. Submission, release and board readers share the same stop test.
- Spec: The coordinator confirmed release after the later resume reaches done, never on interrupt confirmation. As before, dispatch relies on SKILL.md requiring the next completed ordinary instruction to be an explicit resume; it does not parse chat prose.
- Risk: Level 4 proof via `test_resume_leaves_replacement_hold`: a different stop ID survives. `instruct.py:200` checks the current hold under the checkout lock, but Docket has no conditional release. A writer outside that lock could replace it between list and release. A failed release after the done note needs manual reconciliation. No live Docket or UI trial.
- Follow-ups agreed with t75: Docket `crates/docket-core/src/stalled.rs:95` still classifies a re-scope hold older than an hour as stalled and can propagate that to dependants. Dotfiles `~/.claude/hooks/stalled-go.py:116` consumes those rows directly, separately from go-state. The hook can therefore still alert after an hour. Both are outside this change.
