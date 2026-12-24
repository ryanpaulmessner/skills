# Factory: Open Factory Spec drives the work (phase 1)

Status: draft for owner approval, 2026-12-18. Interview in the docket owner chat.

## Goal

One shared Open Factory Spec (OFS 0.2.0) factory in the skills repo describes how every build moves from
Go to close-out: its stages, the worker for each stage, each worker's harness and model, and where Ryan
approves. Coordinators follow it as the foreman, and every stage change is recorded in docket's build
records.

## Why

Ryan's original 2026-12-13 ask was a tracker that works with OFS. Docket's records, graph and views
shipped, but the flow itself lives in the dispatch skill's prose and scripts. The 2026-12-13 blueprint
drifted into a file that nothing reads (251 dispatch commits since, a stale builder model). Two costs
showed up on 2026-12-17/18: switching builds from pi to agy meant hand-relaunching 14 builds, which lost
their Herdr placement and the house guard, and flow rules get rediscovered each session. Success: the
flow sits in one declarative file that agents follow, a harness or model change is a one-line edit, and
recorded stage changes show which paths are routine enough to hand to a deterministic runner (phase 2).

## Non-goals

- A runner program. Phase 2 (the Elixir runner) gets its own spec, filed as the last ticket and blocked
  by all of phase 1.
- Enforcing the graph. Phase 1 records and checks the file; it refuses nothing at runtime.
- Renaming "coordinator" to "foreman" in labels, the docket window or the skills.
- Any change to docket's ticket format, the docket window, or Herdr.
- Chat sessions (owner-chat, skills-chat): they stay outside the factory as Ryan's place to talk.
- Small chat-only changes and `wayfinder` exploration: they stay outside the factory route.
- Running OFS on Warp's cloud, or keeping compatibility with Warp's own runtime schema.
- Anti-goal: a factory file that disagrees with what coordinators actually do. If the file and the flow
  diverge, the work failed even if the file validates.

## Decisions

1. (user) End state is a deterministic runner as foreman (option B). Phase 1 uses agents: the existing
   coordinators are the foreman and follow the factory. Once paths prove routine, they move into a runner
   written in Elixir (OTP supervisors and timed state machines). Chat windows remain for Ryan.
2. (user) One shared factory in the skills repo: `factory.yaml`, the blueprint, and worker files
   (coordinator, builder, reviewer if review is a separate worker). Each tracked repo (skills, docket,
   dotfiles, form-engine) carries only a short file naming itself and its local differences (for
   example docket's Mac check on work_mac).
   Resolution (agent call, sk-xr6.5): the shared factory is the `factory/` folder in skills. Each repo's
   file is `.factory/imports/house.yaml` in its main checkout, an OFS 0.2.0 import file
   (`import.schema.json`): `source: rpmessner/skills`, `path: factory`, no `ref` (dispatch follows the
   skills checkout it runs from), and a `workers` selector naming shared workers. House keys sit under
   `x-house`: `repo` (`owner`, `name`; `name` must match a GitHub remote, so forks pass) and
   `differences`, a list of
   `stage` (a shared stage) and `note`. Why: OFS puts import files at `imports/<alias>.yaml` under a
   factory root, so `.factory/` can later hold a full repo factory that extends the shared one without
   moving the file. A root `factory.repo.yaml` has no OFS meaning, and `factory/` would mix skills' own
   file into the shared tree. A repo without the file runs on the shared factory alone; an invalid
   file stops `launch.py prepare`. `scripts/check.py` checks skills' file;
   `skills/dispatch/scripts/repo_factory.py` reads and checks any repo's.
3. (user) Stage changes are recorded in docket's build records: an append-only stage log in each build's
   loop record (ticket, from stage, to stage, reason, evidence, time, foreman address). Docket's `stage`
   field shows the current stage. (agent call, correcting the interview) The log lives in the loop
   record in the main checkout's build folder, like the rest of the record, and is published by the
   records pull request that close-out already makes. It cannot ride in the build's own pull request:
   merge-approval, integrate and close-out happen after that pull request's head is approved, and a push
   would void the Approve.
4. (user) Skills moves first. Docket, dotfiles and form-engine follow after five skills builds pass the
   whole flow with complete stage logs.
5. (user) The worker keeps the name `coordinator` and declares `workerRole: foreman`. No rename.
6. (user) Phase 1 is done when 10 builds across skills and docket have run the whole factory flow, every
   stage change is logged, and the last 5 builds have no stage change the factory doesn't allow.
7. (user) The last ticket is "Spec phase 2: the Elixir runner", blocked by every phase 1 ticket.
8. (agent call) The blueprint is rebuilt from today's dispatch skill, not revived from the 2026-12-13
   draft (which predates Go marks, capacity, design questions, Mac checks and records publishing). Ryan
   sees the stage graph as a picture in the design pack before approval.
9. (agent call) Gates map onto docket's existing approvals: Go before selection, design questions for
   visible changes, Approve on the Pull requests screen before merge. No new approval surface.
10. (agent call) Each worker declares one harness and model, as OFS requires: coordinator claude-code;
    builder agy with Gemini Neon high. Fallback when a quota runs out (Neon, then Carbon, then pi) is
    house logic under `x-house`, replacing hand relaunches with a written rule. Every launch and relaunch
    goes through the dispatch launcher (sk-p8u), which reads the worker's harness from the factory.
11. (agent call) Dispatch shrinks: stage order, entry and exit conditions, and gates move into the
    factory. The skill keeps procedures (launch, close-out, recovery, models, Go queue), and factory
    stages name them.
12. (agent call) Two phase-1 tools: a factory check (schema validation against OFS 0.2.0 plus a graph
    walk: every stage reachable from start, `end` reachable, workers exist) run by the skills gate; and
    a stage-record command the foreman runs on each change, extending the existing loop record script.
13. (agent call) A stage-change step the factory doesn't allow is still recorded, marked "off-graph"
    with the reason. The 5-clean-builds check (decision 6) counts these.

14. (agent call) Stages are coarse. Dispatch's live build states (launching, working, needs
    coordinator, reported, in review) stay as dispatch procedure inside the build, review and correct
    stages, and are not logged as stage changes.
15. (agent call) "Official validator" means a standard JSON Schema 2020-12 validator run against the
    OFS 0.2.0 schemas pinned at a recorded commit. OFS ships no CLI.
16. (agent call) Builders already launch on agy through the launcher (models.md, `agy:` entries). The
    builder worker file states the current default and changes no behaviour. The switch from pi is not
    part of this work.
17. (user, sk-q-b66d22c3ccbea7ea) Model source: the builder worker file is the default model and the
    per-host default file (`launch.py model set`) goes away. The fallback list, Opus for really complex
    slices, and the newest Fable after three stuck review rounds move into the factory under `x-house`.
    An explicit `--model` still overrides one launch. The out-of-quota marks stay per host as live state.
    Host-specific limits (no Anthropic models, no agy) stay as dispatch procedure.
18. (user, sk-q-b66d22c3ccbea7ea) Side paths: design rounds are a `design` stage before build;
    sent-back (failed checks, conflicts) is a loop from review back to build. Recovery, usage-limit
    fallback and holds are logged as events inside a stage, not stage changes. Design-round builds and
    `--self` builds count toward decision 6's ten.

Proposed stages (to be confirmed in the design pack's flow view): select, prepare, design (visible
changes only), build, review, correct, try-it (visible changes only), publish, merge-approval, integrate, close-out. Spec, design-pack
and ticket filing stay conversational stages that come before Go.

## Acceptance checks

- The factory check passes on the shared factory and fails on a deliberately broken copy (an
  unreachable stage, a missing worker, an unknown key without `x-`).
- An official OFS 0.2.0 schema validator (not our own check) accepts `factory.yaml` and each
  `worker.md` frontmatter.
- A skills build's loop record shows a stage log from select to close-out, matching what its terminal
  and pull request show.
- Changing the builder's model in the worker file changes the next launch's model with no other edit
  (compare `hc get` argv before and after).
- Dispatch's skill no longer states stage order or gates in prose; `rg` for the old stage list finds it
  only in the factory.
- After the docket move, a docket build's ticket shows its current stage in the docket window.
- The phase-2 spec ticket exists, blocked by every phase-1 ticket.

## Verification plan

- Seams: the factory check's command-line entry (fixture factories: good and broken), the loop record
  script's existing tests extended for the stage log, and the launcher's existing tests for harness
  selection. No new seams.
- One end-to-end skills build run by its coordinator, with the stage log compared against the terminal
  and the pull request.
- Skills gate (`check.py`, dispatch suite) green.

## Ask-first boundaries

- Any runtime refusal of off-graph moves (that is phase 2).
- Changes to docket's code or ticket format, or to Herdr.
- Moving a repo beyond skills before the five-build bar in decision 4.
- Adding stages or gates that dispatch doesn't have today.
- Renaming coordinators or chat sessions.

## Left to the builder

- Exact layout of the factory folder and the per-repo file's name. Settled in decision 2's resolution.
- Stage-log line format inside the loop record, as long as it is append-only and machine-readable.
- How the launcher reads the worker harness (parse frontmatter or a generated cache).
- Whether review is a separate worker or an inline stage of the coordinator.
