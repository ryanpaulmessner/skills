## Dispatch from ready

Run `python3 "$D/ready-repos.py"` to list main-checkout frontiers. Report incomplete scans and failed reads; do not treat them as empty frontiers or substitute another tracker. Propose ticket, repo, build name and why each can run now. Omit epics, decision-blocked tickets and work needing Ryan live (logins, in-game probes) from proposals, not from the Go queue. On approval, prepare one standalone brief and isolated worktree per build, then launch as below.

## Prepare and brief

From the coordinator’s Herdr terminal in the docket repo’s main checkout:

```bash
python3 "$D/launch.py" prepare <ticket> --name <build> --branch <type/ticket-slug> \
  [--also <ticket> ...] [--worktree <path>] [--model <provider/model>]
```

New builds start from the repo’s base (`docket branch`: the work branch, else the default branch). For a separate work branch, fetch origin before preparing. Neither branch can be a build branch.

Pick a unique short kebab-case name. The new sibling worktree takes that name; Herdr uses the folder as the visible space title. For an existing worktree (even in another repo), confirm sole ownership and supply its actual branch. Choose an available, authenticated model (`pi --list-models`) per [Billing and fallback](models.md#billing-and-fallback). Use `--also` for tickets carried by this build.

For your own change, add `--self` with repeated `--design 'TICKET QUESTION PROPOSAL OPTION'` or `--design none` using the Design rule below. Work in the printed worktree; skip the brief and `start`. Only a design round needs a self report (path in `loop.md`). Use the same review, gates and close-out. After retirement, another `prepare` replaces `loop.md`. Rewrite `pr.md` for the new change; git keeps the history. Docket assigns the next brief and report paths separately.

For a build, write one file with a `## <blank name>` heading for every `<<FILL: …>>` line in the printed brief. Copy names exactly (e.g. `## TDD seams and other skills`). Each section body replaces its marker line verbatim. Run `python3 "$D/launch.py" fill <ticket> --from <file>`; fix missing or unknown sections and retry on refusal. Review the brief before `start`, which refuses leftover blanks. [brief-template.md](brief-template.md) supplies Standing rules, including for fix rounds. Narrow commit permission if needed.

- Goal: outcome, not steps. Read first: local AGENTS.md, tickets/spec, verified file paths and prior reports.
- Skills: agreed `tdd` seams or why none, plus task-specific skills. Fresh test sessions a brief requires are already authorized by its Standing rules; authorize any other child session here in words. Decisions: settled choices the build must not re-ask.
- Scope: allowed paths, off-limits work, sibling builds and deploy constraints.
- Browser checks: inspect `devserve` registration as well as running units. Keep only applicable instructions, or write “None”.
- **Design round** (Go, `needs_design/missing` or incomplete): keep the `design` label on every ticket. Prepare a fresh throwaway branch from the base. If the mockups must show unmerged work, start from a branch on origin instead and name it in the brief. The build may merge in other branches from origin. Under `## Design` write exactly `Design round: mockups only` (or `prepare --self --design round`). Launch this first, not the real change. Scope only `design-pack` views, prototype and captures per Standing rules. Follow `closeout.md` step 3 for images and retirement. Never publish this branch.
- **Real build:** after the owner's pick, prepare a fresh worktree for the same ticket. Under `## Design` write one `TICKET QUESTION PROPOSAL OPTION` line per build ticket labelled `design`, including `--also`. Read `docket question show QUESTION --json`: require `design_approved: true` and copy `proposal` (64 lowercase hex digits) and `approved_option` (rest of line). Only wholly unmarked work uses `None: nothing a user sees changes`. If any visible change lacks coverage, stop. The coordinator marks the ticket and re-asks per `to-tickets`. Never change labels to bypass review.
- **Visible after launch:** a build launched with `None` whose change turns out visible stops there. Label the ticket `design`, get the owner's pick (a design round in its own worktree, or mockups from this build filed as the design question), then record it: `python3 "$D/launch.py" design <ticket> --design 'TICKET QUESTION PROPOSAL OPTION'` (repeat per design ticket). It runs the launch check. Never edit `loop.md`’s Design lines by hand. Send the build the pick. It cannot drop a design or serve a design round.
- Done when: checkable criteria, exact gate, expected result, tests and evidence.

**Parked build:** With the work committed, report written and terminal finished or gone, run `python3 "$D/launch.py" round <ticket>` instead of `prepare`. It reuses the clean worktree and branch. Fill the new brief as above, including `## This round` (what changed and what to do now). Copy the loop’s Design lines unless replacing `None` with an approved pick. Review and `start` before changing HEAD. A resumed build accepts `unclaimed` or `building` with `stale_claim: true` in `ready --go`, no hold or live writer, and either a place in `next` or a free slot (`remaining` > 0).

## Launch

From the same terminal and checkout, launch sequentially: `python3 "$D/launch.py" start <ticket>`. For a first launch require `unclaimed` in `docket ready --go --json` and capacity’s `next`. Only a mockup round may instead take `needs_design` (`missing`, `incomplete` or revision after `not_approved`) with status `available` and positive `remaining`. Never start over a pending question.

- **0:** native startup confirmed. Keep the printed address, not the reusable name. Check `hc get <address>` for parent, cwd, labels and `die_with_parent: false`. A null `agent` is normal with the `env` wrapper. Recheck capacity and pickup; `start` holds each `--also` ticket against the primary.
- **2:** refused. On capacity status `parked`, stop silently even before `start`: no launch, hold or message. Only the owner runs `docket park --owner` or `docket unpark --owner`; never ask for a return. For `turn_ended`, `build_blocked` or `build_error`, never start a second build. Follow **Wake-ups** for `needs_attention` and `skipped`: read the terminal now for a report, question or error. Use `go-state.py` to distinguish waits and reviews that offline pickup misses. For a build limit refusal, follow **Go queue → Slots**. Otherwise resolve the reported prerequisite before starting.
- **1:** launch attempted, startup or hold unconfirmed. Inspect the ticket’s `loop` document and `hc get <address>`; use `hc read` to diagnose (e.g. missing provider authentication). Never blindly resend or relaunch.
