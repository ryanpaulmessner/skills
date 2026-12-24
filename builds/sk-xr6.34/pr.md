## Summary

Every dispatch start now redeems its docket slot grant once before it starts a turn, when the grant is an enforced one. Docket's collision check (docket PR 471) hands out grants that carry an `admission` with a pinned target tip; until now `launch.py` only looked at a grant and never redeemed it, so docket could not turn that check on.

```diff
 launch.py   go · start · restart · resume · round · fallback · design · after-pick · --self
+  enforced grant (has `admission`):
+    docket slot redeem TICKET JOB ID   -> refusal starts nothing
+    worktree created at the returned tip; terminal labelled docket.launch=<id>
+    interrupted launch: the same id is reconciled, never spawned again
   grant without `admission`: today's flow, unchanged
+launch.py repin <ticket>   fast-forward an untouched preparation to its granted tip
```

- **Nothing changes today.** Docket enforcement is off, so every grant takes the unchanged path.
- A refusal (wrong job, lapsed grant, changed target, newly overlapping pull request) sends nothing and leaves the job waiting.
- An interrupted launch leaves a small receipt in the repo's Git directory. The next run compares it with docket and Herdr and refuses to start a second turn; `recovery.md` → Interrupted redemption says what to do.
- A prepared worktree that is behind the granted tip is refused without moving it; `repin` is the explicit fix.
- `prepare --from` still checks the after-pick slot without redeeming; `start` redeems.
- Factory runner helpers do not redeem: they are children of a build that was already admitted.

## Evidence

Nothing to try by hand until docket turns enforcement on.

- **Before:** with an enforced grant that docket refuses, the CLI still spawned a build, set no label and started from a stale prepared tip.

  **After:** 19 new CLI tests with real Git and a fake docket and Herdr pass. They cover refusals before spawn, concurrent starts launching once, interruption before and after the Herdr call, a live fix labelled before its prompt and never resent, checked `--self`, and `repin`.

- Installed docket 0.1.0 was probed in a scratch repo: `slot redeem`, `slot launch-failed` and `capacity --json` return the shapes this code reads.
- Record-only checked live: this repo's `docket capacity --json` has no `launching` key and its grants carry no `admission`.

Not verified: a real enforced grant against live Herdr.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every launch by every coordinator runs through this code. It is safe to merge because enforcement is off and that path is unchanged; the new behaviour starts only when docket issues enforced grants. Before that is turned on, confirm that docket ends an unused `launching` entry by itself, since a launcher that dies between redeeming and starting waits on that.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
