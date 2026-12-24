## Summary

When `launch.py restart` restarts a build in a fix round, its recovery now resumes at `correct`, not `build`. Foreman accepts a recovery only when `resume_at` is the stage the build was held in. On 2026-12-24 sk-xr6.91 was restarted twice in a fix round, and Foreman kept reading it as held. Its next stage change then disagreed (sk-mlw).

```diff
 launch.py restart -> recovery event
-  resume_at: design (design round) | build (everything else)
+  resume_at: design (design round) | correct (stage log says correct) | build
 resume, fallback: unchanged (they already resume at the logged stage); now pinned by tests
```

Tickets: sk-mlw

## Evidence

- **Before:** restarting in a fix round wrote `resume_at: build` (`'build' != 'correct'`). This matches `builds/sk-xr6.91/loop.md` rows 47 and 56.
- **After:**
  - Restart from a fix round resumes at `correct`, from a build at `build`, and in a design round at `design`.
  - `resume` and `fallback` in a fix round log `correct`.

  These are 93 `restart`/`resume`/`fallback` tests in `test_launch`.
- **Factory:** the recovery edge already allows `correct`, so `factory.yaml` is unchanged.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, the merge-approval check, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** the `resume_at` value in restart's recovery row. A step-up restart only happens in a fix round, so its value is unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
