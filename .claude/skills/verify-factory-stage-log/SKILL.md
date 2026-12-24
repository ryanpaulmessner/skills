---
name: verify-factory-stage-log
description: Model-check that the stage log dispatch writes follows factory/factory.yaml for every order of procedures. Use before committing a change to factory/factory.yaml stages or edges, FACTORY_STEPS or factory_step in launch.py, the stage log in loop_record.py, or any factory_step call in launch.py or closeout.py.
---

# Verify the factory stage log

A TLA+ model of one ticket's builds moving through the dispatch procedures, checked with TLC for every order of those procedures. Run everything from the repo root. `V` below is `.claude/skills/verify-factory-stage-log`.

## The two rules

1. **On graph.** Every stage change a dispatch procedure logs is a step `factory/factory.yaml` allows. Harm when it breaks: the build is counted off-graph in `loop_record.py tally`, and phase 1 of the factory (docs/specs/factory.md, decision 6) cannot finish.
2. **Tracked.** When a procedure finishes, the last logged stage is the stage that procedure put the build in. Harm when it breaks: docket shows the wrong stage for the build, the log leaves out real steps, and the tally counts the build as clean.

Rule 1 is the invariant `OnGraph`. `ResearchPrepareGuarded` also checks that `review → prepare` is unavailable to code builds. Rule 2 is one invariant per place a build can be:

| Invariant | The build is | The log must say |
|---|---|---|
| `StartTracked` | prepared, or its start not confirmed / in or after a design round, or the next build's start not confirmed / building (including send-backs) | `prepare` / `design` / `build` |
| `ReviewTracked` | in an explicitly started review | `review` |
| `FixRoundTracked` | in a fix round on review findings | `correct` |
| `TryItTracked` | in try-it before publish | `try-it` |
| `PublishTracked` | past publish's gates, pull request not posted | `publish` |
| `AwaitingTracked` | waiting for Approve | `merge-approval` |
| `ApprovedTracked` | Approve verified by `closeout.py approved <ticket>` | `integrate` |
| `MergedTracked` | merge verified by `closeout.py retire` | `close-out` |
| `EndTracked` | retired | `end` |

## Does your change touch it

Yes if it changes any row here. The first two rows are generated from the code on every run, so you never edit them in the model.

| Model (`V/FactoryStageLog.tla`) | Code |
|---|---|
| `Edges`, `ResearchEdges`, `Wildcard` (generated) | `factory/factory.yaml` stage graph, research ticket label condition, and `x-house.abandon`, read by `loop_record.stage_graph` |
| `StepRows` (generated) | `FACTORY_STEPS` in `skills/dispatch/scripts/launch.py` |
| `Steps`, `Log`, `RetryLog`, `Exit` | `factory_step`, `_retry_unlogged`, `_warn_unlogged`, `report_unlogged` in `launch.py` (`RETRY_UNLOGGED` generated as `RetryUnlogged`) |
| `From`, `Allowed` | `record_stage` (its `make`), `classify` in `skills/dispatch/scripts/loop_record.py` |
| `Prepare`, `PrepareResearchRevision`, `SelfStart` | `launch.py` `main` (`prepare`/`go` branch), `prepare`, `check_retired`, `research_send_back` |
| `Launch`, `Restart` | `launch.py` `start` (its `factory_step` call, the ancestry and report checks of a restart), `prepared`, `LIFECYCLE` |
| `StartupFailed`, `StartupFallback` | `launch.py` `start` (`confirm` fails after the Terminal is recorded), `switch` (its `factory_step` call) |
| `ReviewStart` | `launch.py` `review_start` (refuses a stage with no `review-start` row) |
| `AfterPickRound` | `launch.py` `start` confirms a live after-pick send and logs the move to build |
| `Round` | `launch.py` `main` (`round` branch, including `--sent-back`), `prepared`, `prepare_round`; `skills/dispatch/closeout.md` → Try it send-back |
| `EnterTryIt` | `skills/dispatch/closeout.md` → Try it before publish; `skills/dispatch/SKILL.md` → Factory (`loop_record.py stage` for unscripted steps) |
| `PublishGates` | `gates`, `read_build`, `review_not_required` in `skills/dispatch/scripts/closeout.py` |
| `PublishPost` | `closeout.py` `push`, `post_pull_request` |
| `Approved` | `closeout.py` `approved` (by ticket, or `--pull` resolved by `build_ticket_for_branch`), `require_approval` |
| `RetireTicket` | `closeout.py` `check_retire`, `ticket` |
| `RetireBranch`, `RetireUnchanged`, `RetireDesign`, `RetireResearchWaiting`, `RetireResearchAccepted` | `closeout.py` `remove_branch`, `check_retire`, `research_reviews` |
| `CanRetire`, `SeenAsRound` | `closeout.py` `read_build` (`prepared_only`, `needs_terminal`, `a.mockups`); `launch.py` `start` (writes the Design lines) |
| `RunPrintedCommand` | `report_unlogged`; `skills/dispatch/SKILL.md` → Factory ("run the commands it prints, in order") |

A new `factory_step` call site, or a new condition on an existing one, is a change to the hand-written rows even when no table changed.

**Sync commit:** `07ac1ce87acdef92ee3ef9590092029100a8d27b`. The model was last confirmed to describe the code at this commit. To see what moved since:

```sh
git log --oneline 07ac1ce87acdef92ee3ef9590092029100a8d27b..HEAD -- factory/factory.yaml skills/dispatch/scripts/launch.py skills/dispatch/scripts/loop_record.py skills/dispatch/scripts/closeout.py skills/dispatch/SKILL.md skills/dispatch/closeout.md
```

If that lists commits you did not check with this skill, the pass below may describe old code: ask the user to run `/maintain-formal-verification-skill`.

## Run

```sh
python3 .claude/skills/verify-factory-stage-log/check.py
```

About 2 seconds. It rewrites `V/FactoryTables.tla` from the code, runs TLC 1.7.4 on `NoFaults.cfg` (every stage-log write succeeds) and `OneFault.cfg` (one write fails; the process retries what is left unlogged, and the coordinator runs the commands its exit report prints), and prints one line per state that breaks a rule. The first run installs TLC and Java through `mise` and needs the network; otherwise set `TLA2TOOLS` and `JAVA`.

- `KNOWN`: listed in `V/known-findings.txt`; these are the findings below, already reported.
- `NEW`: your change, or drift, broke a rule somewhere it held before.
- `GONE`: a known finding no longer occurs.
- Exit 0 when every finding is `KNOWN` and no known finding is `GONE` (`check: only the known findings`). Exit 1 on any `NEW` or `GONE` line, and on a TLC error. A `GONE` line fails the check so a fixed finding is removed from `known-findings.txt` in the same change.
- `TLC did not finish` is an error in the model or toolchain, never a finding.

## Read a NEW line

1. Get the path. Check `V/FactoryStageLog.tla` with the `/statechart` skill, once with config `V/NoFaults.cfg` and once with `V/OneFault.cfg`, giving it `V/view.ts` as the view. Its report gives the shortest path to each broken rule in plain words. (When no rule breaks it also draws the chart.)
2. Replay that path on the real code. Each step of the path names a script; give `replay.py` the matching `FACTORY_STEPS` procedure names in order:

   ```sh
   python3 .claude/skills/verify-factory-stage-log/replay.py prepare launch publish published approved publish published
   ```

   Procedure names: `prepare`, `launch`, `launch design round`, `after-pick round`, `review-start`, `round`, `round sent back`, `publish`, `publish skip review`, `publish visible`, `published`, `approved`, `merged`, `retired`, `retired design round`, `abandoned`, `startup fallback`, `startup design fallback` (quote the names with spaces). `FAIL` before a name makes that procedure's next log write fail; `hand:<stage>` runs the printed command. Steps that log nothing (a commit, Ryan's Approve, the merge) have no word.
3. Decide:
   - The replay shows the same log as the path, and each step can really be run in that order (check the guard in the code the table above names): **a bug in the code.** Report it with the path. Do not edit the model, the rules or `known-findings.txt` to make it pass.
   - A step cannot happen in the code (a guard refuses it), or the replay logs something else: **the model is wrong.** Fix the action's guard in `FactoryStageLog.tla` from the code and say what was wrong.

## When the change is intended

- **A table changed** (`factory.yaml` edge, `FACTORY_STEPS` row): nothing to edit; `check.py` regenerates. If a rule in "The two rules" no longer states what the factory promises (a new stage, a procedure that should end elsewhere), change that invariant and its row above, and say in your report what the old and new wording are and where the change was decided.
- **A procedure's guard or a `factory_step` call changed:** edit that action in `FactoryStageLog.tla` so each conjunct still points at code. One procedure run is one action; `publish` and `retire` are two actions each because they can stop between their two `factory_step` calls.
- **A known finding is fixed:** its lines print `GONE`. Delete exactly those lines from `known-findings.txt`.
- Then run both, and require `mutants.py` to exit 0:

  ```sh
  python3 .claude/skills/verify-factory-stage-log/check.py
  python3 .claude/skills/verify-factory-stage-log/mutants.py
  ```

  `mutants.py` (about 20 seconds) breaks the code in memory and requires `check` to catch each break. A `MISSED` line means the model did not catch that mutation: fix the model or the rule, or replace the mutant in `MUTANTS` if the row it removed no longer exists.
- Move the sync commit above to the new commit only after you have read the diff of the covered files since the old one and confirmed each row of the table still describes the code.

## Known findings

No open findings in `known-findings.txt`.

Fixed:

- **A. Fixed by sk-xr6.8.** A republish or a send-back round after `approved` was not logged. `factory.yaml` now has the edge `integrate → review` (a failed merge or a sent-back pull request needs review and a fresh Approve). `FACTORY_STEPS` logs `publish`, `publish visible` and `round` from `integrate` along that edge. Replay `prepare launch publish published approved publish published` now logs `integrate → review → publish → merge-approval`. Its lines were removed from `known-findings.txt`.
- **B. Fixed by sk-xr6.9.** A fix round after publish's gates pass logs `publish → review → correct`.
- **C. Fixed by sk-xr6.10.** A failed stage-log write no longer silences the rest of the log. A failed write stops its procedure and leaves that stage and every later stage of the procedure unlogged. The process warns at once, naming the stage, and prints no command. A later `factory_step` in the same process (`go --self`) retries the unlogged stages first, once each and in order; a retry that fails again does not block its own steps. At process exit the script prints one command per stage still unlogged, in order. Replay: `FAIL prepare hand:select hand:prepare launch publish published approved merged retired prepare`; each printed command is a `hand:` word, since each procedure is its own process here.

## Scope

Checked: every order of the actions above for one ticket, up to 2 builds on it and at most 1 failed log write.

Assumed, not checked:
- The live after-pick case starts from a running non-prototype build with a recorded pick at `design`. The CLI tests cover recording the pick and matching the grant; the model covers the stage write after the send is confirmed.
- The CLI interprets docket routing and the Design record correctly. `PublishGates` explores both skip and normal routing for a non-visible build; a visible build takes only the normal route. The publish CLI tests check the routing input and the gate evidence at the pushed head.
- For an explicitly logged try-it before publish, `review-start` records review and the coordinator records `try-it` by hand. `EnterTryIt` models that manual write succeeding. Publish can still fill missing stages in lazily. Other manual writes only replay the commands from an exit report, in order before the next procedure.
- A process that is killed never reaches its exit report. Its warning names the stage that failed; the coordinator checks that stage in the log before anything else. The model does not cover a kill, and the retry is per process: a later process does not retry what an earlier one left unlogged.
- `approved` runs only while the pull request waits for Approve or was already verified; no fix round, `review-start` or publish after the merge.
- `round` and publish run only on a build whose startup was confirmed. `prepared()` also lets `round` through after an unconfirmed start, where it would log nothing.
- `restart` runs only while the builder owes a report (building, in a fix round, in a design round) or after an unconfirmed start.
- Each action's guard matches its procedure's real checks. These are hand-written from the code in the table.

Not covered:
- The docket stage against the log, and the half-written retry in `loop_record._append_entry`.
- Two procedures at once on one ticket (`factory_step` reads the stage before it takes the loop lock).
- Events (`fallback`, `recovery`, `hold`, `needs-coordinator`), `launch.py resume` and `brief`, the tally arithmetic.
- A start whose `hc run` fails before a Terminal is recorded (`Launch: attempted`, no Terminal): neither `restart` nor `fallback` can pick it up.
- Review verdicts and heads on the stage moves (`review=`, `head=`, `HEAD_MOVES`, `REVIEW_EXITS`, check entries), and `record_stage` refusing a second `end`.
- `closeout.py` `tip-merge`, `regate`, `queue` and `hand-over`: they change the pull request head or merge it and log no stage.
- The other state tables: `LIFECYCLE` and `STARTUP` in `launch.py`, `QUEUE` in `merge_queue.py`, `PLANS` in `closeout.py`.
- Whether an approval is real: `require_approval` and the pinned merge command, or `research_reviews` and docket's Accept. The research model covers retirement with resources present or already removed, and a fresh build after a logged review is sent back after cleanup. The CLI tests cover the docket decision used by `research_send_back`.
- Builds prepared before the factory (no stage log), and the `--also` tickets of a build.
