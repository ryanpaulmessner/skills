## Summary

Coordinators now run a try-it step in close-out: Ryan tries each user-facing change on a running preview, with a walkthrough, before its push card.

```diff
 dispatch close-out
   review, gates, commit T
+  user-facing (changes match the repo's try_it.paths)?
+    worktree clean at T; the builder's preview (owner try-it-<ticket>) runs T
+    run the walkthrough seed, then `walkthrough record` (a failing step goes back to the builder)
+    ask review_ui --url --walkthrough --video --sha T, and wait
+      Works                 -> push
+      Found a problem       -> note to the build pane, fix, commit again,
+                               `foreman commit --sha <new>` (committed -> committed), new card
+      preview can't show it -> ask push --no-try-it "<why>"
   push done -> preview-cleanup.py try-it-<ticket> -> open_pr -> merge
```

- **Brief template:** builders start their preview as `FOREMAN_SESSION=try-it-<ticket>`, so build cleanup leaves it running. Their report gains a `## Try it` block: unit, URL, walkthrough, seed and recording.
- **`preview-cleanup.py --list-stale`:** lists try-it previews whose ticket is closed or abandoned, or whose stage is `pr_open`, `merged` or `done`. It never removes anything; a committed ticket keeps its preview.
- **orient:** runs the stale listing and recommends removal.
- **foreman skill:**
  - the review_ui row gains the four try-it flags, and the push row gains `--no-try-it`;
  - it describes the answer sets (Looks right / Change it, or Works / Found a problem);
  - it adds the after-commit fix loop.
- **Missing CLI flags:** if `ask review_ui --url` prints usage, close-out posts a CLI install chore.

## Evidence

- **Before:** close-out removed every build preview before review, so the review card had nothing to try.
- **After:**
  - `python3 -m unittest discover -s skills/dispatch/scripts`: 67 tests OK. The new tests cover owner removal, the stale cases (closed, abandoned, pr_open, a committed ticket kept, unreadable reads reported as unknown) and the brief's Try it block.
  - `scripts/check.py`: 0 errors at ~2499/2500 always-on tokens.
  - The flow was used by hand this week on the review card and push gate tickets.
- **Flake:** `test_done_beats_idle` failed once in four runs; it is timing-sensitive and was not changed here.

## Merge Danger

**Door:** two-way. Skill text and one script.

**Blast Radius:** every coordinator close-out for user-facing work. That's the intent: the board's push gate refuses an untried UI push in repos with `try_it` paths (foreman today).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
