## Launch a build or fix round

A `ticket=<id>` terminal with `role=issue-chat` is a conversation, not a build or evidence of a claim. Exclude it when checking pickup, ownership or recovery.

From the coordinator’s Herdr terminal in the main checkout, launch sequentially. Pick one:

```bash
# New build: --branch uses <kind>/<ticket-id>-<slug> (e.g. fix/x-1-demo), never the base
python3 "$D/launch.py" go <ticket> --name <build> --branch <branch> --model <model> --from <fills file>
# Fix round on a parked build
python3 "$D/launch.py" round <ticket> --from <findings file> [--model <provider/model|claude:model>]
```

Run `python3 "$D/ready-repos.py"` to list main-checkout frontiers. Report incomplete scans and failed reads; do not treat them as empty frontiers or substitute another tracker. Propose ticket, repo, build name and why each can run now. Omit epics, decision-blocked tickets and work needing Ryan live (logins, in-game probes) from proposals, not from the Go queue. Launch only approved work.

New builds start from the repo’s base (`docket branch`: the work branch, else the default branch). For a separate work branch, fetch origin before preparing. Neither branch can be a build branch.

Pick a unique short kebab-case name. The new sibling worktree takes that name; Herdr uses the folder as the visible space title. For `--worktree <path>` (even in another repo), confirm sole ownership and supply its actual branch. Choose an available, authenticated model (`codex debug models` for Codex, `pi --list-models` for pi, `claude:<model>` for Claude Code) per [Billing and fallback](models.md#billing-and-fallback). Use `--also` for tickets carried by this build.

For your own change, replace `--from <fills file>` with `--self` with repeated `--design 'TICKET QUESTION PROPOSAL OPTION'` or `--design none` using the Design rule below. Work in the printed worktree. Only a design round needs a self report (path in `loop.md`). Use the same review, gates and close-out. After retirement, a new build replaces `loop.md`. Rewrite `pr.md` for the new change; git keeps the history. Docket assigns the next brief and report paths separately.

## Fills file

Write a `## <blank name>` heading for every `<<FILL: …>>` line in [brief-template.md](brief-template.md). Copy names exactly (e.g. `## TDD seams and other skills`). Each body replaces its marker verbatim. Review before launch. Narrow commit permission if needed.

- Goal: outcome, not steps. Read first: local AGENTS.md, tickets/spec, verified file paths with the line ranges to start from, and prior reports.
- Skills: agreed `tdd` seams or why none, plus task-specific skills. Fresh test sessions a brief requires are already authorized by its Standing rules; authorize any other child session here in words. Decisions: settled choices the build must not re-ask.
- Scope: allowed paths, off-limits work, sibling builds and deploy constraints.
- Browser checks: inspect `devserve` registration as well as running units. Keep only applicable instructions, or write “None”.
- **Design round** (Go, `needs_design/missing` or incomplete): keep the `design` label on every ticket. Prepare a fresh throwaway branch from the base. If the mockups must show unmerged work, start from a branch on origin instead and name it in the brief. The build may merge in other branches from origin. Under `## Design` write exactly `Design round: mockups only` (or `--self --design round`). Launch this first, not the real change. Scope only `design-pack` views, prototype and captures per Standing rules. Follow `closeout.md` step 3 for images and retirement. Never publish this branch.
- **Real build:** after the owner's pick, prepare a fresh worktree for the same ticket. Under `## Design` write one `TICKET QUESTION PROPOSAL OPTION` line per build ticket labelled `design`, including `--also`. Read `docket question show QUESTION --json`: require `design_approved: true` and copy `proposal` (64 lowercase hex digits) and `approved_option` (rest of line). Use `None: nothing a user sees changes` for wholly nonvisual work. For `visual: specified`, skip mockups and write `Specified: the owner described the look` (`--self --design specified`); launch copies the owner’s quote, and with `--also` supply one line per ticket in order (Specified, pick or None). If any visible change lacks coverage, stop. The coordinator marks the ticket and re-asks per `to-tickets`. Never change labels to bypass review.
- **Visible after launch:** a build launched with `None` whose change turns out visible stops there. Label the ticket `design`, get the owner's pick (a design round in its own worktree, or mockups from this build filed as the design question), then record it: `python3 "$D/launch.py" design <ticket> --design 'TICKET QUESTION PROPOSAL OPTION'` (repeat per design ticket). It runs the launch check. Never edit `loop.md`’s Design lines by hand. Send the build the pick. It cannot drop a design or serve a design round.
- Done when: checkable criteria, exact gate, expected result, tests and evidence.

**Fix round:** Commit the work, finish the report and wait for the terminal to finish or disappear. Reuse the clean worktree and branch without changing HEAD. In the findings file write `## This round` (what changed and what to do now). Omitted fills carry over. Keep Design unless replacing `None` with an approved pick. `launch.py round --from` first asks docket for a `fix_round` slot and sends nothing until it is granted; on `waiting`, rerun when the grant arrives. A resumed build accepts `unclaimed`, `granted` or `building` with `stale_claim: true` in `ready --go`, no hold or live writer, and a place in `next`, a free slot (`remaining` > 0) or a live `fix_round`, `resume` or `step_up` grant in `granted` (which also admits `waiting_for_slot`).

## Checks and recovery

For a first launch require `unclaimed` or `granted` in `docket ready --go --json` and capacity’s `next`. The build after a design pick is a finishing job, listed in `granted` and never in `next`: run `docket slot ask <ticket> after_pick`, then on the Slot granted notice run `go` or `start`. That grant admits only a real build with the approved pick under `## Design`, once the design round is retired. Only a mockup round may instead take `needs_design` (`missing`, `incomplete` or revision after `not_approved`) with status `available` and positive `remaining`. Never start over a pending question.

For new Pi launches, `launch.py` requires `provider/model` (refusing unqualified names at prepare, round or restart), starts Pi without the brief prompt, answers any worktree trust prompt with the session-only refusal, types `/model <provider/model>` with `hc keys` (two Enters) if the status line does not show the launch model and `Bifrost · pinned`, sends the brief only after both match, and then confirms startup and claims the ticket. If either check still fails, it records `startup unconfirmed` with the screen evidence and sends nothing.

- **0:** native startup confirmed. Keep the printed address, not the reusable name. Check `hc get <address>` for parent, cwd, labels and `die_with_parent: false`. A null `agent` is normal with the `env` wrapper. Recheck capacity and pickup; launch holds each `--also` ticket against the primary.
- **2:** refused. On capacity status `parked`, stop silently: no launch, hold or message. Only the owner runs `docket park --owner` or `docket unpark --owner`; never ask for a return. For `turn_ended`, `build_blocked` or `build_error`, never start a second build. Follow **Wake-ups** for `needs_attention` and `skipped`: read the terminal now for a report, question or error. Use `go-state.py` to distinguish waits and reviews that offline pickup misses. For a build limit refusal, follow **Go queue → Slots**. Otherwise resolve the reported prerequisite before starting.
- **1:** launch attempted, startup, claim or hold unconfirmed. After confirmed first startup, launch claims each build ticket listed as `unclaimed`, `granted` or `waiting_for_slot` and not yet in progress before launch. If a claim fails, claim the named ticket by hand. Inspect the ticket’s `loop` document and `hc get <address>`; use `hc read` to diagnose (e.g. missing provider authentication). Never blindly resend or relaunch. If startup failed and the terminal is gone or finished, with no report for this round and a clean worktree at base (or `Round HEAD` for a fix round), run `python3 "$D/launch.py" restart <ticket> [--model <provider/model>]` to retry the same brief.

**Failed `go`:** Resume at the failed stage. `prepare` creates the worktree and brief (same flags without `--from`). Fix missing or unknown sections and retry `python3 "$D/launch.py" fill <ticket> --from <fills file>`. With a complete brief and no live build, run `python3 "$D/launch.py" start <ticket>`.
