## Summary

`coordinator-start` gains a focus-only call that can never start a session, for the coordinator control the docket window is getting (docket-dnc.37.20).

```text
coordinator-start --focus --expect ADDRESS REPO
  ADDRESS is a live terminal labelled role=coordinator with cwd = REPO's main checkout
      -> focus exactly that terminal; stdout "<repo>: focused ADDRESS"; exit 0
  terminal gone or finished | another repo's coordinator | not a coordinator |
  Herdr app unreachable | focus call fails
      -> one stderr line, exit 1, nothing started
  --expect without --focus -> usage error, exit 2

coordinator-start [--focus] REPO      # unchanged: start or reuse
```

## Try it

From the skills checkout after merge, in any terminal:

```sh
coordinator-start --focus --expect t75 ~/dev/utils/skills
```

You should see the skills coordinator's terminal come to the front and `skills: focused t75`. With a made-up address, such as `t0zzz`, you should see `coordinator-start: t0zzz is not a live coordinator for skills` and nothing new in the space list.

## Evidence

- **Before:** `--focus` started a new coordinator when none was found and returned 0 when the Herdr app was unreachable. With fake `hc` and `herdr-app`: an absent, finished, wrong-repo or wrong-role address each triggered a launch.
  **After:** every `--expect` case is tested to record no `hc run`; success prints the exact line; each refusal is one stderr line with exit 1. Plain start, reuse and `--focus` outputs are pinned unchanged.
- Real, run by the coordinator from the branch: made-up address → exit 1, one line; the dotfiles coordinator's address with the skills repo → `t16s is not a live coordinator for skills`, exit 1; its own address → `skills: focused t75`, exit 0. The list of coordinator terminals was the same before and after (t75, t16s, t17q).
- 134 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch.

**Not verified:** docket's window has not called it yet; the real "Herdr app unreachable" case is covered by the fake only.

## Merge Danger

**Door:** two-way

**Blast Radius:** launcher

The installed `coordinator-start` is a link into this checkout, so it changes when main is synced.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
