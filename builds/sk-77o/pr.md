## Summary

When a dispatch command waits on, or gives up on, the main checkout lock, it now says who holds it. Since sk-xr6.61, publish already waits up to 180 seconds for the lock; a timeout still said only `main checkout lock busy after 180s; retry`. On 2026-12-19 publish sk-rjs lost its push this way to a `launch.py round` the coordinator had just sent, with nothing naming it.

```diff
 waiting for main checkout lock
+waiting for main checkout lock (held by launch.py round, pid 41237)
 main checkout lock busy after 180s; retry
+main checkout lock busy after 180s (held by launch.py round, pid 41237); retry
```

- The lock holder writes `.git/dispatch-git-holder` with its command and PID. The record is for messages only; the `.git/objects` flock still decides who has the lock.
- A missing, stale or unreadable record leaves the messages as they are today.
- Main's wait, timeout and `DISPATCH_GIT_LOCK_TIMEOUT` override are unchanged. The build's earlier 120-second push wait was dropped in favour of main's.

## Evidence

Nothing to try by hand without two dispatch commands colliding on the lock.

- **Before:** with another process holding the lock, publish timed out with `main checkout lock busy after 5s; retry` after its gates passed (the original report, on the branch's first round).

  **After:** real-Git CLI tests in `test_closeout.py`:
  - a push waits two seconds, prints the holder once, and pushes;
  - with `DISPATCH_GIT_LOCK_TIMEOUT=0.2`, publish refuses after its gates, names the holder, and creates no remote branch;
  - in a linked checkout, both holder records are removed after use.

- `test_ask.py`: 17 tests pass. Real flock tests show missing, stale and unreadable records never change who gets the lock.

## Merge Danger

**Door:** two-way

**Blast Radius:** every dispatch command that takes the main checkout lock

They now write and remove one extra file under `.git`, and two messages can name the holder.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
