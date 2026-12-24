# Design pack: SkillOpt first experiment on code-review

Spec: docs/specs/skillopt-first-experiment.md · Ticket: sk-i4k.2 · Drawn at: skills HEAD 206fc0d (the base of this branch) · Legend: green = added, amber = gate that reuses an existing approval, red = halt or reject

No code exists for the experiment, so every diagram below is proposed. "Now" parts name the existing source they were read from.

## Data

Not skipped: the brief asks for fixtures, labels and scores, and the run writes files rather than tables. The spec changes no table or column (docket keeps no database), so this view is for orientation only: it shows the run's files, not a schema. Field names follow spec decisions 3 to 7 and 19.

```mermaid
erDiagram
    FIXTURE {
        string id "+ fixture id"
        string split "+ train, selection or test"
        string bug_family "+ grouping key, disjoint across splits"
        string base_sha "+ fixed"
        string head_sha "+ fixed"
        bool clean_control "+ true for the 3 controls"
    }
    GOLD_FINDING {
        string id "+ label id"
        string axis "+ standards, spec or risk"
        string rule "+ stable rule id"
        string file "+ path in fixture"
        string lines "+ start-end"
    }
    EPISODE {
        string fixture_id "+ FIXTURE id"
        string skill_version "+ seed, candidate or best"
        int attempt "+ 1 or 2 (retry)"
        string exit_status "+ ok, nonzero, auth, usage_limit, timeout"
        string hook_evidence "+ path to hook log"
        string audit_result "+ clean or violation"
        int usage_quota "+ from Codex output"
    }
    SCORE {
        string fixture_id "+ FIXTURE id"
        int tp "+ matched gold"
        int fp "+ unmatched finding"
        int fn "+ unmatched gold"
        float soft "+ F1 or clean-control 0/1"
        bool hard "+ reported, not gated"
        bool format_failure "+ missing findings block"
    }
    RUN_RECORD {
        string seed_sha256 "+ seed file hash"
        string dataset_hash "+ fixtures and labels"
        string skillopt_commit "+ 1bbd797 pin"
        string codex_version "+ CLI version"
        string model_id "+ target model"
        string verdict "+ go, no_go, no_headroom or halted"
    }
    FIXTURE ||--o{ GOLD_FINDING : "has"
    FIXTURE ||--o{ EPISODE : "run in"
    FIXTURE ||--o| SCORE : "scored as"
    RUN_RECORD ||--o{ EPISODE : "contains"
```

| Record | Change | Reversible? | Rows |
| --- | --- | --- | --- |
| Fixture repos (`evals/code-review/`, generated) | + new, from fixture specs | Yes (regenerate) | 12 |
| Gold labels | + new, frozen by SHA-256 before the seed run | Yes until the seed run, then new run | about 9 to 18 |
| Run record (build folder) | + new, outside installed skill dirs | Kept as evidence | 1 per run |
| `skills/code-review/SKILL.md` body | ~ only after a go, as a reviewed diff | Yes (git) | 0 unless go |

## State

### Now: no experiment exists

From: no code. Single-review flow as it is today, from `skills/code-review/SKILL.md` "Giving a review" at 206fc0d: pin, gather, axes, aggregate. Nothing scores it and nothing records its output.

### Proposed: the experiment run

Checked by `statechart` (design-pack step 2). The model is kept outside the repo; its copy is in the build's evidence folder (see below). The model moves through the run's states, with the Codex quota and attempts counted, and a candidate's guardrail violation rejecting it. Checked rules: TypeOK, NoSpendBeforeApproval (no attempt before the owner approves the paid run), AcceptNeedsCleanRun (no accepted candidate with a violation), AcceptOnlyAfterDecide, and NoDeadlock. All hold.

```mermaid
---
title: "SkillOpt experiment run"
---
stateDiagram-v2
  classDef added fill:#1f4d2e,stroke:#4ade80,color:#e5ffe9
  classDef halt fill:#4d1f1f,stroke:#f87171,color:#ffe5e5
  s0: Spec drafted
  s1: Owner approval
  s2: Prepare
  s3: Baseline
  s4: Halted
  s5: Optimize
  s6: Evaluate
  s7: Decide
  s8: Done
  [*] --> s0
  s0 --> s1: owner gets the spec
  s1 --> s2: owner approves the spec [paid run starts]
  s2 --> s3: worktree and tripwires ready
  s3 --> s4: ceiling, usage limit or infra failure
  s3 --> s5: episodes done
  s5 --> s4: ceiling, usage limit or infra failure
  s5 --> s6: episodes done
  s6 --> s4: ceiling, usage limit or infra failure
  s6 --> s7: scores in
  s7 --> s8: candidate rejected or no guardrail violation: candidate accepted
  class s0,s1,s2,s3,s5,s6,s7,s8 added
  class s4 halt
```

Source model: `Experiment.tla` and `Experiment.cfg` with `view.mjs` in the scratch folder `/tmp/sk-i4k2-scratch` (copied to `builds/sk-i4k.2/evidence/statechart/`). Rerun: `TLA2TOOLS=<tla2tools.jar> JAVA=<java 11+> <skills>/skills/statechart/scripts/statechart Experiment.tla --config Experiment.cfg --view view.mjs --out <new-dir>`.

What the chart leaves out (hidden by the view, all self-loops or silent steps): spend within a running state, violation marks, and the verdict rule. Those live in the spec's verdict table and are checked by the scorer, not by this machine.

Rules the spec states that this chart does not model, and where they are checked:

| Spec rule | Checked by |
| --- | --- |
| Seed scores recorded before any optimizer call | Run record timestamps (acceptance 9) |
| Test IDs absent from optimizer prompts | Grep of prompt log (acceptance 10) |
| Attempts ≤ 30, optimizer calls ≤ 3 | Counters in the run record (acceptance 12) |
| Strict `>` gate and 0.08 margin | Scorer tests and verdict function (acceptance 1, 13) |

Stop-rule states (verdict, guardrail violation, cap, quota, usage limit, twice-failed episode) all lead to Halted or Decide above. Each halt names its reason in the run record.

## Flows

Each step that fires a state event is marked. Hooks apply where the house guard runs.

```mermaid
sequenceDiagram
    participant O as Owner
    participant C as Coordinator
    participant R as Runner
    participant F as Fixture repo (scratch)
    participant X as Codex exec (target)
    participant S as Scorer
    participant P as Codex exec (optimizer)

    O->>C: approves spec (Phase 0a)
    C->>R: Phase 0a: scorer tests, hook proof without model
    R->>F: plant violation, run house hook scripts
    F-->>R: blocked and allowed cases, evidence
    O->>C: approves Phase 0b (quota) and ceiling
    Note over R,X: hooks apply here (owner decision 7)
    R->>X: seed episode, read-only sandbox, no network
    X-->>R: review and findings block (usage read)
    R->>S: findings vs frozen labels
    S-->>R: soft, hard, format flag
    Note over R: guardrail violation halts the run
    R->>P: failure reflections, train split only
    P-->>R: one bounded patch (≤ 3 calls)
    R->>X: candidate on selection, then test once
    R->>S: scores
    S-->>O: verdict per table (go, no-go, no headroom, halted)
    Note over O: go opens a reviewed diff to code-review, never adoption
```

Failure paths that matter most:

- **Hook not loaded inside Codex** (Phase 0b): the run stops (owner decision 7). No seed episode runs without proven hooks.
- **Usage-limit error mid-run**: the runner halts once and records it. It does not fall back to another account.
- **Infrastructure error on an episode**: retried once (spec decision 16), then halted. Never scored as zero.
- **Candidate guardrail violation**: candidate rejected, run ends at Decide.

## UI

Skipped: the spec changes no page. No screen, copy or navigation changes. The only user-visible result is the verdict, and it is a file read by the owner.
