## Summary

One command starts a repo's coordinator, and the dispatch skill says what to do on each line docket sends.

```text
coordinator-start [--focus] [repo-path]
  main checkout of the repo (a worktree path resolves to it)
  live terminal labelled role=coordinator there?
    yes -> "already running at <address>", focus it
    no  -> hc run --bg --outlive-parent --name <repo>
             --label role=coordinator --label herdr.space=<repo> -- claude "<orient, then act on the go queue>"
           "started at <address>"; focus only with --focus
  Herdr unreadable -> refuse, non-zero exit
```

The dispatch skill's "Wake-ups" paragraph becomes a four-row table: `ready: <ids>` (one or many), question `answered`, question `reopened`, `#<n> merged`. Each is a prompt to read current state, never an approval by itself.

Change from the accepted defaults: the launch uses `hc run` rather than `herdr-app space.new`, because the latter left the terminal unnamed and a shell alive after the agent exits. The result is the same: a space named after the repo.

Also carries the coordinator's pending ticket and question records, and the brief for sk-nda.3.

## Evidence

- **Before:** no launch command; a new session in a repo whose coordinator had ended sat idle while five go marks waited (docket's side is docket-dnc.40). The skill described two of the four line kinds.
  **After, scratch repo with the real `hc` and a stand-in program:** first run printed `probe-d3m: started at t12f`; `hc get` showed name `probe-d3m`, labels `role=coordinator` and `herdr.space=probe-d3m`, the scratch folder, `die_with_parent: false`. Second run printed `probe-d3m: already running at t12f` and focused it. Everything created was removed.
- Seven CLI tests with real git and fake `hc`/`herdr-app`: no coordinator, reuse, a labelled terminal in a worktree does not count, Herdr unreadable refuses, `--focus`, app absent, bad folder. Coordinator rerun after merging main: dispatch script tests OK; `scripts/check.py`: 0 errors.

**Not verified:**
- A real Claude Code coordinator has not been started with it: that is the owner's to try (it can launch real builds).
- No fresh-agent run of the wake-up table.
- The `~/.local/bin/coordinator-start` link is not created; it needs the owner's approval.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

The script does nothing until run. The table replaces text every coordinator loads.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
