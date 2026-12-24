# sk-77o build report

## Changed

After its gates pass, `closeout.py publish` now allows up to 120 seconds to reacquire the checkout locks for `push`. The ticket checkout and any linked code checkout share that wait budget. Other phases and commands keep their existing timeouts and messages.

Publish prints one wait notice per contended checkout lock. The notice and any timeout name the command and PID when a holder record is available. Dispatch still locks `.git/objects`. The optional `.git/dispatch-git-holder` sidecar carries diagnostics only; it cannot grant or deny the checkout lock. No changes to Docket.

## Evidence

- The real-Git CLI regression failed before the fix with `gates feat/demo: ok` followed by `failed at push feat/demo: main checkout lock busy after 5s; retry`.
- The same test now holds the lock in another process for six seconds, sees one wait line naming `launch.py round` and its PID, and verifies the feature ref on the local bare remote.
- The timeout test injects a 0.2-second bound while another process holds the lock. It checks that publish names the holder in the refusal and leaves the remote branch absent. Removing the holder suffix from the timeout made the test fail as expected.
- `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_closeout.py' -k CloseoutTest.test_publish_push -k CloseoutTest.test_linked_publish_regate_approved_retire`: 3 passed. The linked checkout test also checks that neither checkout keeps a sidecar after publish.
- `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_ask.py'`: 17 passed. The new test exercises a real `.git/objects` flock with missing, stale, and unreadable holder records; each case waits without naming a holder and acquires normally once the flock is released.

## Review

- **Standards: Ready.** No Critical or Important findings. The timeout uses the existing closeout step and checkout-lock path. The sidecar only adds diagnostics to the existing flock loop. The test-only timeout override adds no CLI flag or environment setting.
- **Spec: Ready.** No open findings. The longer wait applies to the publish push phase only. The coordinator approved the narrow `sync-main.py` pass-through and advisory sidecar. The separate main-test repair is the cherry-pick required by the brief.
- **Risk: Ready.** No open findings. During review, fixed sidecar cleanup to use an absolute path because the linked checkout context restores the current directory before releasing its lock. The safety fact is that `.git/objects` remains authoritative. The real-flock fallback tests verify that a sidecar without a live holder never affects lock admission or produces a holder name. The advisory notice can be generic if the holder exits or is still recording its details.

Not verified: a full 120-second wait, two simultaneously contended linked checkouts, or a live GitHub publish. The tests use a real local remote and stub the forge calls. No browser check was required. No remaining build work.

## Commits and final gates

- `e90ba22` fixes sk-77o.
- `99a20fd` cherry-picks the two main-test fixes from `81919a6` for sk-xr6.24.
- Passing HEAD: `99a20fd5d1e0419e5047a67371d8aa9d05443dba`. The worktree is clean.

`closeout.py gate sk-77o` ran the following commands, in this order. `builds/sk-77o/gates.json` records exit 0 for each at the passing HEAD.

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Final output:

```text
check_gate sk-77o: ok
gates fix/sk-77o-publish-lock: ok
```

The first invocation hit the shell tool's 900-second limit and left no receipt. The rerun with the longer tool timeout completed and wrote the receipt before the coordinator's Herdr suggestion arrived. `docket check` in the main checkout returned valid, with no errors and one unrelated closed-children warning for epic `sk-i4k`. No child terminals were started.
