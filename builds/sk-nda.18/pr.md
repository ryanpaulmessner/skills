## Summary

`coordinator-start --focus --expect` now accepts the coordinator docket reports for the repo, so the docket window can focus the global fallback coordinator for a repo that has none of its own.

```diff
 coordinator-start --focus --expect ADDRESS REPO
   ADDRESS must be a live terminal (hc), and
     labelled role=coordinator with cwd = REPO's main checkout
+    OR the address `docket coordinator --json` reports for REPO   # label | agent | config | global
   -> focus it; "<repo>: focused ADDRESS"; exit 0
   anything else -> one stderr line, exit 1, nothing started
+  docket missing, failing, unparseable, or REPO not in its output -> first rule only
```

The launcher learns the global coordinator only from that docket command; it never reads the owner's config file. Start, reuse and `--focus` without `--expect` are unchanged.

## Try it

After merge, in the docket window, click the coordinator control for GW2 (which has no coordinator of its own). Or from any terminal:

```sh
coordinator-start --focus --expect t1 ~/dev/games/gw2
```

You should see the docket coordinator's terminal come to the front and `gw2: focused t1`. (Check `docket coordinator --json` first if the address may have changed.)

## Evidence

- **Before:** `--expect t1 <gw2>` was refused with `t1 is not a live coordinator for gw2`: the global coordinator carries no role label and sits in the home folder. Tests for all four docket sources failed with `t4 is not a live coordinator for demo`.
  **After:** a live address docket reports for the repo is focused and the line names the selected repo; a finished or different address, and another repo's labelled coordinator, are refused; a missing, failing or junk docket falls back to the label rule. No `hc run` in any `--expect` case.
- Real, run by the coordinator from the branch: a made-up address with the GW2 path, and the dotfiles coordinator's address with the GW2 path, each refused with one line, exit 1; its own address with the skills path printed `skills: focused t75`.
- 138 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch.

**Not verified:** the positive global case was not run for real, on purpose: it would pull the docket coordinator's terminal to the front of the owner's screen. The owner's click in the Try it step is that check, and the ticket stays open for it.

## Merge Danger

**Door:** two-way

**Blast Radius:** launcher

The installed launcher is a link into this checkout and changes when main is synced.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
