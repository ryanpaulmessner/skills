# sk-xr6.7 report, round 2: the owner's D1–D6 answers folded into the runner spec

Status: complete. Docs only: no code and no tickets.

## What changed (1fa689a)

`docs/specs/factory-runner.md`:
- **New decisions.** A section "Owner answers to the draft's open decisions" holds decisions 34–39. Each is marked as the owner's and cites its question ID:
  - 34 (D1 A, sk-q-c404f9d27eae12d2): when `factory.yaml` changes under the runner, in-flight builds finish, it prints one line and selects nothing new until a runner with the new pin runs.
  - 35 (D2 A, sk-q-46302318f74f1c8b): the `x-house.runner: watch | drive` key, changed by a PR the owner approves and reread every poll. A missing key means `watch` (my addition).
  - 36 (D3 B, sk-q-8720a367463d706a): the done bar covers only repos that aren't parked.
  - 37 (D4 A, sk-q-b2c2b95c77fbcfac): the reviewer runs on pi with a strong model at high reasoning, on the metered API, with tokens per review measured from the `agent` lines.
  - 38 (D5 A, sk-q-849f577131bcf441): covered-repo notices go to a docket Inbox message plus a terminal line.
  - 39 (D6 A, sk-q-a63ce45e1b0f6714): the foreman repo is onboarded to docket with its own prefix and coordinator.
- **Decisions for the owner.** The section is now one line: none open, all six answered (decisions 34–39). The intro line also points there.
- **Places that depended on the answers:**
  - d14: a digest mismatch is handled by decision 34.
  - Hold causes: `factory-changed` is dropped (it was only for D1 B).
  - d26: the repo mode is set by decision 35.
  - d27: covered-repo reports follow decision 38.
  - d17: the reviewer tier now names pi at high reasoning.
  - State-table row 1 gains the guard "live blueprint digest equals the compiled one".
- **d29, rollout order before phase W** (D6 and sk-q-9c758ac40537f025): onboarding the foreman repo (owner approval in its main checkout) and sk-k6c must both land before the first runner build ticket. Phase R now says form-engine moves when it returns from parked.
- **d30, the done bar** (Q10 #10, narrowed by D3): every tracked repo that isn't parked (skills, docket and dotfiles today), and the last 5 runner builds across them with no missing-rule hold. form-engine's first runner build becomes its own ticket.
- **Acceptance checks.**
  - New check 9 covers D1: in-flight builds finish and nothing new is selected until a runner with the new pin runs.
  - New check 10 covers D2: the mode key, with a missing key or `watch` meaning watch, and merges flipping the mode.
  - Check 15 now requires the reviewer's `agent` lines to show pi at high reasoning, with tokens recorded (D4).
  - Check 21 now requires both the Inbox message and the terminal line (D5).
  - Checks 22 and 23 no longer require form-engine (D3).
  - Later checks are renumbered, and the verification plan's references to them are updated.
- **Ask-first:** driving a repo needs its mode set to `drive` (decision 35).

`docs/specs/factory-runner.design.md`:
- Data: the mode key row and attribute are now firm: changed by an owner-approved PR, a missing key means `watch`.
- State: the per-repo section explains that "the owner sets drive or watch" means merging a PR to the key. The bug-path steps are annotated to match.
- The per-build guard list adds the digest guard on row 1. The pack notes the model leaves it out, because it can only stop a select and never adds a step.

## TLC

I did not rerun it, because no answer changes a modelled state, event or rule:
- D2 maps onto the per-repo model's existing owner actions, and its starting mode `watch` matches a missing key.
- D1 adds one guard that can only stop a select.
- D3 to D6 touch no machine.

The appendix is unchanged. The first round's runs stand: per-build 1,046 states, all six rules hold; per-repo 40 states, both rules hold.

## Review (this session)

- **Standards:** no owner name and no `/home/` paths in either file. Decision cross-references were checked after renumbering. Every new decision cites its question ID.
- **Spec:** all six answers are folded in, the Decisions for the owner section is gone apart from its pointer line, and the dependent decisions, acceptance checks and pack are updated. The rollout order puts onboarding before the first runner build ticket, which sk-k6c also blocks.
- **Open (minor):** one choice of mine goes beyond D2: a missing mode key means `watch`. It is the safe default, and the per-repo model already starts there.

## Final gate

Command list, in order: `python3 scripts/check.py`. It passed (0 errors) at HEAD 1fa689a60e514d967e5553ca7b56b50c8c46b1cc and is recorded with `closeout.py gate` (`gates docs/sk-xr6.7-runner-spec: ok`).

## Commits

- a8c49c5 draft spec
- 6593d48 design pack
- 1fa689a D1–D6 answers folded in

No terminals were started.
