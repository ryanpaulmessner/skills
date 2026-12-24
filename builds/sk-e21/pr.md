## Summary

Each initiative (top-level epic) can have its own coordinator. Skills' part 5 of docket's epic-coordinators spec.

```text
coordinator-start <repo> --scope <epic>
  checks <epic> is a top-level epic (docket show)
  labels role=coordinator, scope=<epic>; tab "coordinator <epic>"
  lookup, duplicate refusal and recovery see only the same scope
  refuses --pair / --global with --scope

go-state.py, launch.py (read own labels via hc get)
  scope label      -> docket ready/stalled --scope <epic>
  no label, a live initiative coordinator -> --scope repo
  no label, none   -> calls and output exactly as before
  unreadable own terminal -> exit 1 (unknown)

launch.py
  scoped coordinator: every build ticket must sit under its epic; build labelled scope=<epic>
  repo coordinator: refuses a ticket under a live initiative coordinator
  scope, capacity and pickup rechecked under the checkout lock at start

orient: lists coordinators per repo by scope; uncovered initiatives "covered by repo coordinator"
```

## Evidence

- **Before:** no `--scope` flag; go-state and launch read the whole repo queue for every coordinator; a launch could take any ticket.
- **After:** scratch repo with installed docket and two approved epics: `ready --go --json` and `stalled --json` with `--scope xx-lnp` returned only xx-lnp.1, with `--scope xx-376` only xx-376.1; `--scope repo` returned both, and only xx-376.1 once a fake live xx-lnp coordinator existed. Tests: a mixed-initiative launch is refused naming the stray ticket; a lost label between prepare and start cannot widen the launch; a malformed scope exits 1.
- Real queue here, no scope: `go-state.py` output unchanged, 0.6 s.
- `python3 scripts/check.py`: 0 errors. Unit tests: 413 pass, also under Python 3.9. Orient lookup check 5/5.

## Merge Danger

**Door:** two-way

A coordinator started with `--scope` keeps its label after a revert; stop it before reverting.

**Blast Radius:** medium

Every coordinator's go-state and launch now call `hc get` on their own terminal first. If that read fails, go-state reports unknown (exit 1) instead of an answer. Turn-end checks (dotfiles dot-zng) still read the whole repo: until dot-zng lands, a scoped coordinator can be held at turn end by another initiative's stalled ticket.

**Merges with main:** sk-ap4 (restart) was merged by the build in a round: a restarted scoped build keeps `scope=<epic>` and uses the restart model (test `test_restart_scoped_build`). sk-dt7 (headless `--expect`) was merged at publish; one coordinator commit (7f2f794) makes lookup only read labels to sort by scope, so sk-dt7's contract refusal message stands.

**Not verified:** a real initiative coordinator; none has been started. The docket window's Start for an initiative is the first caller.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
