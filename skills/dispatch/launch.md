## Dispatch from ready

Run `python3 "$D/ready-repos.py"` to list main-checkout frontiers. Report incomplete scans and failed reads; do not treat them as empty frontiers or substitute another tracker. Propose ticket, repo, build name and why each can run now. Omit epics, decision-blocked tickets and work needing Ryan live (logins, in-game probes) from proposals, not from the Go queue. On approval, prepare one standalone brief and isolated worktree per build, then launch as below.

## Prepare and brief

From the coordinator’s Herdr terminal in the docket repo’s main checkout:

```bash
python3 "$D/launch.py" prepare <ticket> --name <build> --branch <type/ticket-slug> \
  [--also <ticket> ...] [--worktree <path>] [--model <provider/model>]
```

Pick a unique short kebab-case name. The new sibling worktree takes that name; Herdr uses the folder as the visible space title. For an existing worktree (even in another repo), confirm sole ownership and supply its actual branch. Choose an available, authenticated model (`pi --list-models`) per [Billing and fallback](models.md#billing-and-fallback). Use `--also` for tickets carried by this build.

For your own change, add `--self`. Work in the printed worktree; skip the brief, `start` and report. Use the same review, gates and close-out. After retirement, another `prepare` replaces `loop.md`. Rewrite `pr.md` for the new change; git keeps the history. Docket assigns the next brief and report paths separately.

For a build, write one file with a `## <blank name>` heading for every `<<FILL: …>>` line in the printed brief. Copy names exactly (e.g. `## TDD seams and other skills`). Each section body replaces its marker line verbatim. Run `python3 "$D/launch.py" fill <ticket> --from <file>`; fix missing or unknown sections and retry on refusal. Review the brief before `start`, which refuses leftover blanks. [brief-template.md](brief-template.md) supplies Standing rules, including for fix rounds. Narrow commit permission if needed.

- Goal: outcome, not steps. Read first: local AGENTS.md, tickets/spec, verified file paths and prior reports.
- Skills: agreed `tdd` seams or why none, plus task-specific skills. Decisions: settled choices the build must not re-ask.
- Scope: allowed paths, off-limits work, sibling builds and deploy constraints.
- Browser checks: inspect `devserve` registration as well as running units. Keep only applicable instructions, or write “None”.
- Done when: checkable criteria, exact gate, expected result, tests and evidence.

## Launch

From the same terminal and checkout, launch sequentially: `python3 "$D/launch.py" start <ticket>`. The primary ticket must be in capacity’s `next` and `unclaimed` in `docket ready --go --json`.

- **0:** native startup confirmed. Keep the printed address, not the reusable name. Check `hc get <address>` for parent, cwd, labels and `die_with_parent: false`. A null `agent` is normal with the `env` wrapper. Recheck capacity and pickup; `start` holds each `--also` ticket against the primary.
- **2:** refused. Resolve the reported prerequisite before starting.
- **1:** launch attempted, startup or hold unconfirmed. Inspect the ticket’s `loop` document and `hc get <address>`; use `hc read` to diagnose (e.g. missing provider authentication). Never blindly resend or relaunch.
