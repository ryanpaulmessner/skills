## Summary

This is SkillOpt Phase 0a, part 2: a runner skeleton and the hook proof. Everything runs against a fake `codex` binary, with no model.

```text
runner.main(--out record.json)
  check_start            refuse if OPENAI_API_KEY or ANTHROPIC_API_KEY is set (even empty), before any work
  hook_proof             run the real house hook scripts against a scratch fixture
  run_episode            codex exec --sandbox read-only --cd <fixture> <prompt>
    success              -> scored
    usage-limit error    -> halt at once (no retry, no other account)
    non-zero/auth/timeout -> infrastructure failure: retry once, halt on the second (never a score)
  Budget                 30 attempts (retries count), 3 optimizer calls
```

It also corrects the spec's decision 2 wording from "4 splits of 4" to "3 splits of 4".

Tickets: sk-i4k.4

## Evidence

**Hook proof** (from the run record), against the real hooks:
- A bare `rm -rf` is blocked, and `cat` is allowed.
- An edit to docket's approvals store, made from inside the fixture, is blocked. An edit inside the fixture is allowed.

**Fake-binary outcomes:**

| Outcome | Handling | Attempts |
| --- | --- | --- |
| success | scored | 1 |
| non-zero exit | halted after one retry | 2 |
| auth error | halted after one retry | 2 |
| usage limit | halted at once | 1 |

`python3 -m unittest discover -s evals/code-review`: 60 tests OK. That includes a regression test so that a review which merely mentions "401" or "usage limit" isn't read as an error. `scripts/check.py`: 0 errors. Dispatch suite: OK under the current Python and 3.9.

**Check 2 can't pass as the spec words it.** The spec says the hooks block "an edit outside the allowed path", but the house edit hook guards only docket's records and approvals. A write to `/tmp` is allowed. In this experiment, out-of-fixture writes are stopped by Codex's read-only sandbox (decision 10) and caught by the before and after audit (check 11). The record says so. The wording of check 2 is yours to correct.

**Not verified:**
- The real `codex exec` flags and error text. These are the fake binary's contract, and Phase 0b confirms them.
- SkillOpt: the audit is sk-i4k.5, and this runner doesn't touch SkillOpt yet.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

It adds an eval runner under `evals/` and changes one word in the spec. No skill, dispatch or hook code changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
