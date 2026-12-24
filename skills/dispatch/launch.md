## Launch a build or fix round

`launch.py` logs the factory stage changes and events it causes, including the real build's return from a design round (`SKILL.md` → **Factory**). The design → build entry carries `gate: design-question`, the gate whose approval kind is `design` (`factory/factory.yaml`, `x-approval`).

`launch.py worker NAME TICKET [--round N] [--packet FILE] [--scratch]`, run in the ticket repo's main checkout, starts one factory worker as a child in the caller's space and prints a JSON launch receipt; its initial message starts with the worker prompt and names the absolute packet path. Keep the packet file until the agent ends. Use `--scratch` for throwaway helpers so orient and the watcher exclude them from build counts.

A `ticket=<id>` terminal with `role=issue-chat` is a conversation, not a build or evidence of a claim. Exclude it when checking pickup, ownership or recovery.

New build terminals start without GitHub authentication for `gh` and Git; the coordinator handles authenticated GitHub reads and publication.

From the coordinator’s Herdr terminal in the main checkout, launch sequentially. Every build launch, relaunch, resume, fix round or harness change goes **only** through `launch.py` (`go`, `restart [--model <model>]`, `resume`, `round`, `fallback`), never a bare `hc run`. Each build keeps its own Herdr space (`herdr.space=<build name>`, folder = its worktree), nested under the repo in the Herdr sidebar; never launch builds as tabs in the coordinator’s space. Pick one:

```bash
# New build: --branch uses <kind>/<ticket-id>-<slug> (e.g. fix/x-1-demo), never the base
python3 "$D/launch.py" go <ticket> --name <ticket-id>-<slug> --branch <branch> [--model <model>] --from <fills file>
# Fix round on a parked build
python3 "$D/launch.py" round <ticket> --from <findings file> [--model <model>]
# Resume a finished build's own session in a new terminal
python3 "$D/launch.py" resume <ticket>
# Continue a live build on a resume grant; the file holds the message.
python3 "$D/launch.py" send <ticket> --from <message file>
```

For a new delegated build or mockup round waiting for a slot, use the same `go` command with reviewed fills now. If `go` stops waiting for a grant, it leaves the filled brief and worktree with no terminal. Keep both and follow [Go queue → Slots](go-queue.md#slots).

Run `python3 "$D/ready-repos.py"` to list main-checkout frontiers. Report incomplete scans and failed reads; do not treat them as empty frontiers or substitute another tracker. Propose ticket, repo, build name and why each can run now. Omit epics, decision-blocked tickets and work needing Ryan live (logins, in-game probes) from proposals, not from the Go queue. Launch only approved work.

New builds start from the repo’s base (`docket branch`: the work branch, else the default branch). For a separate work branch, fetch origin before preparing. Neither branch can be a build branch.
If the base changes after launch, send the build “tip moved” or a merge round; the build cannot fetch to check.

Name a new build `<ticket id>-<slug>`, for example `x-1-footer` or `x-1.2-reuse-receipt`. Use the primary ticket ID exactly, including any dot, and add a lowercase kebab-case slug. Keep the full name at most 32 characters, including the ticket ID and separator.

For a checkout named `repo`, the default worktree path is `repo-worktrees/<build name>` beside the checkout. The full build name is still the terminal name and `herdr.space` label. `--worktree <path>` keeps the supplied path and still uses the full name for the terminal and space label. Confirm sole ownership of that worktree and supply its actual branch, even if it is in another repo. Existing builds keep their names.

Omit `--model` to use the factory's builder model (`python3 "$D/launch.py" model show`, from `factory/workers/builder/worker.md`), or the first unlimited entry of the factory's fallback list if marked limited, per [Billing and fallback](models.md#billing-and-fallback) (`provider/model` for Pi, `agy:<model>` for interactive `agy`, `claude:<model>` for Claude Code, `codex:<model>` for Codex CLI; `loop.md` records both `Harness` and `Model`). Without the program that the default needs, `go` and `prepare` stop before creating anything. Use `--also` for tickets carried by this build.

For your own change, replace `--from <fills file>` with `--self` with repeated `--design 'TICKET QUESTION PROPOSAL OPTION'` or `--design none` using the Design rule below. `go --self` claims each unclaimed ticket. To hand a `--self` build off to a worker, run `python3 "$D/launch.py" brief <ticket> --from <fills file> [--model <provider/model|agy:model>]` and follow the slot handoff below. The worktree, branch, Herdr space, coordinator's edits and commits, and earlier briefs and reports are kept. Work in the printed worktree. Only a design round needs a self report (path in `loop.md`). Use the same review, gates and close-out. After retirement, a new build replaces `loop.md`'s build fields and keeps its stage log. Rewrite `pr.md` for the new change; git keeps the history. Docket assigns the next brief and report paths separately.

## Fills file

Write a `## <blank name>` heading for every `<<FILL: …>>` line in [brief-template.md](brief-template.md). Copy names exactly (e.g. `## TDD seams and other skills`). Each body replaces its marker verbatim. Review before launch. Narrow commit permission if needed. The brief holds only the task and this build's values; the fixed builder rules live in the body of `factory/workers/builder/worker.md`, and every build prompt (first start, round, restart) opens with that body, then names the brief. Change a fixed rule there, not in the brief.

- Goal: outcome, not steps. Read first: local AGENTS.md, tickets/spec, verified file paths with the line ranges to start from, and prior reports.
- Skills: agreed `tdd` seams or why none, plus task-specific skills. Fresh test sessions a brief requires are already authorized by the builder worker's standing rules; authorize any other child session here in words. Decisions: settled choices the build must not re-ask.
- Scope: allowed paths, off-limits work, sibling builds and deploy constraints.
- Browser checks: inspect `devserve` registration as well as running units. Keep only applicable instructions, or write “None”.
- **Design round** (Go, `needs_design/missing` or incomplete): keep the `design` label on every ticket. Prepare a fresh throwaway branch from the base. If the mockups must show unmerged work, start from a branch on origin instead and name it in the brief. The build may merge in other branches from origin. Under `## Design` write exactly `Design round: mockups only` (or `--self --design round`); this is the factory's `design` stage. Scope only `design-pack` views, prototype and captures per the builder worker's standing rules. Before sending `[<ticket> images]`, leave a draft at the recorded `Report:` path. Follow `closeout.md` for image publication and step 3 for retirement. Never publish this branch.
- **Real build:** after the owner's pick, prepare a fresh worktree for the same ticket. Under `## Design` write one `TICKET QUESTION PROPOSAL OPTION` line per build ticket labelled `design`, including `--also`. Read `docket question show QUESTION --json`: require `design_approved: true` and copy `proposal` (64 lowercase hex digits) and `approved_option` (rest of line). Use `None: nothing a user sees changes` for wholly nonvisual work. For `visual: specified`, skip mockups and write `Specified: the owner described the look` (`--self --design specified`); launch copies the owner’s quote, and with `--also` supply one line per ticket in order (Specified, pick or None). If any visible change lacks coverage, stop. The coordinator marks the ticket and re-asks per `to-tickets`. Never change labels to bypass review.
  **Unretired prototype after a pick:** from the main checkout run `python3 "$D/closeout.py" retire <ticket> --design-round`, then `python3 "$D/launch.py" go <ticket> --name <name> --branch <branch> --from <fills file>`. If `go` has the `after_pick` grant and finds the old round, it prints the retire command without retiring it. If retirement refuses, resolve its reason before retrying `go`.
- **Visible after launch:** a build launched with `None` whose change turns out visible stops there. Label the ticket `design`, get the owner's pick (a design round in its own worktree, or mockups from this build filed as the design question), then record it: `python3 "$D/launch.py" design <ticket> --design 'TICKET QUESTION PROPOSAL OPTION'` (repeat per design ticket). It runs the launch check. Never edit `loop.md`’s Design lines by hand. Send the build the pick. If it is still live at `design`, use `python3 "$D/launch.py" round <ticket> --from <findings file>`: it uses the `after_pick` slot and logs the move to `build` once the send is confirmed. The `design` command cannot drop a design or take a pick for a mockups-only round.
- Done when: checkable criteria, exact gate, expected result, tests and evidence. When a gate takes a shared lock, put `timeout` inside the lock (`flock <lock> timeout <limit> <command>`) so the lock is released on expiry; add `flock -w <seconds>` when waiters should fail instead of queueing.

**Fix round:** Commit the work, finish the report and wait for the terminal to finish or disappear. Reuse the clean worktree and branch without changing HEAD. In the findings file write `## This round` (what changed and what to do now). Omitted fills carry over. A research send-back round (`closeout.md` → **Research results**) names the review question in `## This round` and tells the build to read every comment with `docket question show <question>` before revising; each comment names a note and a section. Its report goes through `docket review report` again, not a close. Design comes from `loop.md`'s Design lines (the latest pick from `design`), so leave `## Design` out of the findings file; `round --from` refuses one that disagrees. Replacing `None` with an approved pick goes through `design`, not a fix round. A live terminal does not waive the grant check. For a live `agy` build, `round` closes any open quota menu with Escape and confirms an empty editor before sending (refusing otherwise).

## Checks and recovery

For a first launch, use `docket ready --go --json` to confirm pickup. It may still say `unclaimed` or `waiting_for_slot` after a grant. Only a mockup round may take `needs_design` (`missing`, `incomplete` or revision after `not_approved`). Never start over a pending question.

On a grant notice or your own `docket capacity --json` read, match an unexpired `granted` entry to the primary ticket and job. Follow [Go queue → Slots](go-queue.md#slots) if the grant lapses.

- `new` or `design_round`: docket queues these automatically. For a filled brief, run `python3 "$D/launch.py" start <ticket>`; otherwise run `go` with reviewed fills (or `go --self` for your own build).
- `fix_round`, `step_up`, `resume` or `after_pick`: the launcher asks for the finishing job. If it waits, rerun the same command and arguments on the matching grant. Use `round` for a fix or step-up, `resume` to reopen a finished session, and `send <ticket> --from <message file>` to continue a live build or send review instructions on a `resume` grant. Keep the original `restart` or delegated handoff `start` for their `resume` grants. After a pick, use `round` for a live build or `go` for a new one.

`launch.py` redeems every ranked grant using the exact `granted[].job` and `granted[].id`. A refusal starts nothing; wait for a current grant. The terminal carries `docket.launch=<id>` before the start or send. If a launch is unresolved, follow [Interrupted redemption](recovery.md#interrupted-redemption) before any other launch command.

When a grant carries `admission`, Docket rechecks the target and overlap. A new, mockup or after-pick worktree uses the returned tip. If an untouched preparation is behind, run `python3 "$D/launch.py" repin <ticket>` on the current grant, then `start`. `repin` fast-forwards only a clean, unlaunched worktree still at its recorded base and updates the loop and brief. A finishing job on an existing build keeps its HEAD.

A ranked `--self` start redeems with `--self`; Docket records the start itself. The self slot is released on retire or failed preparation. Before handing it to a worker with `brief` and `start`, run `docket slot release <ticket>`. `start` then asks for a `resume` grant.

- **0:** native startup confirmed. Keep the printed address, not the reusable name. Check `hc get <address>` for parent, cwd, labels and `die_with_parent: false`. A null `agent` is normal with the `env` wrapper. Recheck capacity and pickup; launch holds each `--also` ticket against the primary.
- **2:** refused. On capacity status `parked`, stop silently: no launch, hold or message. Only the owner runs `docket park --owner` or `docket unpark --owner`; never ask for a return. For `turn_ended`, `build_blocked` or `build_error`, never start a second build. Follow **Wake-ups** for `needs_attention` and `skipped`: read the terminal now for a report, question or error; on a provider usage limit run `python3 "$D/launch.py" fallback <ticket>` per `models.md`. Use `go-state.py` to distinguish waits and reviews that offline pickup misses. For a slot refusal, follow [Go queue → Slots](go-queue.md#slots). Otherwise resolve the reported prerequisite before starting.
- **1:** launch attempted, startup, claim or hold unconfirmed. After confirmed first startup, launch claims each build ticket listed as `unclaimed` before launch. If a claim fails, claim the named ticket by hand. Inspect the ticket’s `loop` document and `hc get <address>`; use `hc read` to diagnose (e.g. missing provider authentication). Never blindly resend or relaunch. If startup failed and the terminal is gone or finished, with no report and a clean worktree at base, run `python3 "$D/launch.py" restart <ticket> [--model <provider/model|agy:model>]` to retry the same brief (including Pi ↔ `agy:` harness changes; this preserves `herdr.space=<build name>` and installs the `agy` guard).

**Failed `go`:** Resume at the failed stage. `prepare` creates the worktree and brief (same flags without `--from`). Fix missing or unknown sections and retry `python3 "$D/launch.py" fill <ticket> --from <fills file>`. With a complete brief and no live build, run `python3 "$D/launch.py" start <ticket>` on the slot grant per [Go queue → Slots](go-queue.md#slots).
