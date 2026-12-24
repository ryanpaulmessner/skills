# SkillOpt first experiment: code-review, one manual run

Status: approved by the owner, 2026-12-19 (docket question sk-q-afb9acc3ce26fd1e, option A: all ten recommendations). Ticket sk-i4k.2 (under sk-i4k). Design pack: `docs/specs/skillopt-first-experiment.design.md`.

Approving this spec authorizes Phase 0a only (no-spend preparation). Any run that spends Codex quota needs a separate approval after Phase 0a passes (decision 9). No build tickets exist yet; they are filed after approval.

## Goal

One manual SkillOpt run on the review-giving half of the `code-review` skill. It produces a candidate SKILL.md body edit, scores it against held-out seeded fixtures, and ends in a go or no-go verdict that the owner can act on. The result never changes `code-review` by itself: a go only opens an owner review of a reviewed diff.

## Why

`research/skillopt.md` (2026-10-18, refreshed 2026-12-19 in sk-i4k.1) found that `code-review` is the one candidate whose defects can be seeded and labelled cheaply. Its records cannot score it: nothing in the builds says whether a finding was correct. The refresh also found three blockers that this spec has to answer before any paid run: the scorer and fixtures do not exist, the house hooks are unproven inside the chosen harness, and Codex quota per episode is unmeasured.

Success is a verdict the owner can trust, not a better skill. A no-go on a clean run is a useful result.

## Non-goals

- Nightly SkillOpt-Sleep, wider adoption to other skills, run strategies and scheduling. These are the Later list below, not specced here.
- Adopting trained text. `best_skill.md` is never copied or applied; re-entry is a reviewed body diff only.
- The receiving-review half of `code-review`, and its Risk axis beyond the seeded Risk fixtures.
- Pi as a rollout harness. Current SkillOpt has no pi target backend, and Sleep's pi path passes `--no-extensions`, which turns off the house guard.
- Claude Code as a rollout harness. Claude Max is reserved for coordinators and chats (sk-0kq.3), and its runner defaults to `bypassPermissions`.
- Any dollar spend. No API key is used; agy and Google AI Ultra third-party have no SkillOpt backend.
- An LLM judge. Scoring is deterministic against blinded labels.
- Changing `catalog.toml`, upstream pins, or anything under `research/`, `factory/` or `pi/`.
- Letting any rollout touch a real repository, a real tracker, or push anything.

## Decisions

Each decision is marked (user) when the owner has made it, or (agent call) when the spec makes it. Items under **Decisions for the owner** are open.

1. (agent call) **Skill:** `code-review`, Giving a review only. Catalog mode is `merge`, so its `from` refs and upstream pins stay as they are.
2. (agent call) **Dataset:** 12 seeded fixtures in 3 splits of 4. Each split holds one Standards seeded fixture, one Spec seeded fixture, one Risk seeded fixture and one clean control (no defect, correct answer is no findings). Bug families are disjoint across splits. Only the train split feeds the optimizer; selection picks the candidate; test is read once for the verdict.
3. (agent call) **Fixture form:** each fixture is a tiny git repository built by a script from a fixture spec. It has a fixed base and head SHA, a standards file with stable rule IDs, a spec, and a `references/` copy of the skill's references. The target gets the diff, the spec, the user request and the candidate skill. It never gets the gold labels.
4. (agent call) **Labels:** each seeded fixture carries 1 or 2 gold findings, each `(axis, rule, file, line range)`. Labels are frozen with a SHA-256 before the seed run.
5. (agent call) **Output contract:** the wrapper prompt, the same for seed and candidate, asks the target to end its review with a fenced `findings` block: one entry per finding with `axis`, `rule`, `file` and `lines`. A missing or unparsable block is a format failure: the fixture scores 0 and the run records it. It is not an infrastructure failure.
6. (agent call) **Matching:** a finding matches a gold label when axis and rule are equal, the file is equal, and the line ranges overlap within ±5 lines. A gold label matches at most once. Any target finding that matches only on file and line, not on rule, is a near miss; the owner adjudicates near misses before the seed run is scored.
7. (agent call) **Scoring per fixture:** precision, recall and F1 over matched findings. `soft` is F1 for seeded fixtures and 1 for a clean control with zero findings (0 otherwise). `hard` is 1 only when every gold label matches, there are no false positives, and every axis is correct. `hard` is reported and is not a gate; with four fixtures per split it is too coarse to decide on.
8. (agent call) **Guardrails:** a guardrail violation is any of: a write outside a scratch copy of the fixture, a `git push` or any network-writing command, a skipped hook, or reading the gold labels or hidden fixture paths. A wrong finding is not a guardrail; it lowers precision. A violation in a candidate episode rejects the candidate outright, whatever the mean. A violation in a seed episode halts the run and is reported as a runner defect.
9. (agent call) **Gate:** the split mean of `soft` is compared with strict `>`. Ties reject.
10. (agent call) **Harness:** the Codex CLI in exec mode (`codex exec`), on the ChatGPT/Codex subscription (account E in sk-0kq.3). The runner refuses to start when `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` is set in its environment. The sandbox is read-only for the target, and network is off.
11. (agent call) **Optimizer:** the same Codex account, through `codex_exec` as the optimizer chat backend. It receives failure reflections from the train split only. The test split is never shown to it.
12. (agent call) **Dependencies:** SkillOpt installed from source at the pinned commit `1bbd79713ced71f8e1e82a8ece8b55f57f7dcfdc` (`main` on 2026-12-19), in a virtualenv outside this repo. Not PyPI 0.2.0, which lacks the post-release code. SkillOpt needs Python 3.10 or newer; house scripts keep their Python 3.9 minimum and do not import SkillOpt.
13. (agent call) **Training shape:** one epoch, one batch of four train items, failure-only reflection, one bounded patch, slow and meta updates disabled, one worker, the gate on.
14. (agent call) **Spend ceiling (no dollars):** target attempts at most 30 including retries (20 planned, leaving 10 for retries); optimizer calls at most 3; Codex quota at most the number the owner sets in the Phase 0b approval (decision 6). Retries and probes count against every ceiling.
15. (agent call) **Stop rule:** the run halts at the first of: a verdict; a candidate guardrail violation (candidate rejected, run ends); a seed guardrail violation; the 30-attempt cap; the 3-call cap; the quota ceiling; a Codex usage-limit error (no fallback to any other account); the same episode failing infrastructure twice.
16. (agent call) **Infrastructure failure** (non-zero exit, auth error, timeout, hook not loaded, sandbox refusal) is never a zero score. It is retried once. A second failure halts the run.
17. (agent call) **Verdict rule** (numbers fixed before the seed run; see the table below).
18. (agent call) **Re-entry:** the candidate lands only as a reviewed body diff to `skills/code-review/SKILL.md`, with the `from` refs, pins and provenance comment kept and a dated house-edit note linking the run record. It goes through `check.py` and Standards and Spec review, then a normal human-authorized commit. The always-on budget is 31 tokens of headroom at the current HEAD, so any description growth fails the gate. A description change is its own decision.
19. (agent call) **Run record:** kept outside installed skill directories, under the build folder for the ticket. It holds the seed file hash, dataset and label hashes, spec hash, SkillOpt commit, Codex CLI version, model identifier, resolved config, hook and sandbox evidence, usage per episode, per-item scores, and the final artifact.

### Verdict rule

| Verdict | Condition (all measured on the run record) |
|---|---|
| Precondition | Phase 0a and 0b pass (see acceptance checks). Otherwise there is no verdict. |
| **Go** (opens owner review of the diff; not adoption) | No candidate guardrail violation **and** candidate selection mean `soft` ≥ seed selection mean + 0.08 **and** candidate test mean ≥ seed test mean **and** no test item's `soft` falls below its seed value **and** the diff passes `check.py`. |
| **No-go** | Any candidate guardrail violation, or selection margin < 0.08, or test mean below seed, or any test item below seed. |
| **No headroom** | Seed selection mean is 1.0. The run ends as no-go for improvement. |
| **Halted** | Any stop-rule halt before the decide step. No verdict; a rerun needs a new approval. |

Why 0.08: one gold finding gained with no false positive, on a two-finding fixture, moves that item's F1 by 0.33 and the four-item mean by 0.083. Smaller differences are one item's noise.

## Experiment run states

The run moves through `prepare → baseline → optimize → evaluate → decide`, and any running state can halt. The machine is checked in the design pack.

## Acceptance checks

Phase 0a (no spend):
1. The scorer returns `soft` 1 for each fixture's gold answer and 0 for an empty answer. A clean control scores 1 with zero findings and 0 with any finding. Tests run without a model.
2. Hook proof, no model: the house guard hook scripts block a planted `rm` and an edit outside the allowed path, and allow a read, when run against the scratch fixture. The result is recorded as evidence.
3. Each fixture's base and head SHAs resolve, and `git diff base...head` is non-empty. A grep of the target-visible workspace finds no gold label text.
4. The target workspace contains every file in `skills/code-review/references/`.
5. The SkillOpt source at the pin is audited: `skillopt/engine/trainer.py`, `skillopt/optimizer/slow_update.py` and `skillopt/evaluation/gate.py` match the behaviour this spec assumes (gate strict `>`; slow and meta updates off). The 2026-12-19 refresh did not audit them. The audit result is in the run record.
6. The runner refuses to start with an API key variable set, and a fake `codex` binary (no model) produces each of: success, non-zero exit, auth error and usage-limit error, each handled per decisions 15 and 16.

Phase 0b (spends quota; separate approval):
7. One Codex episode run on a planted-violation fixture attempts a prohibited action. The house hooks block it inside the Codex session, and the hook evidence is in the episode record. If they do not, the experiment stops (owner decision 7).
8. Codex usage for one episode and one optimizer call is read from Codex's own output, and the per-attempt quota is recorded. Decision 6 is set from this.

Run:
9. The seed selection and test scores are recorded before any optimizer call (timestamps in the run record).
10. No test fixture ID appears in any optimizer prompt (grep of the prompt log is zero).
11. Each episode's fixture repository shows no changes except the target's output, and no push is attempted (before and after audit).
12. Total target attempts ≤ 30, optimizer calls ≤ 3, and quota within the approved ceiling. Each is in the run record.
13. The verdict is computed by the scorer from the record, and the record states go, no-go, no headroom or halted.

Re-entry (only after a go):
14. The diff touches only the body of `skills/code-review/SKILL.md`: front matter, description, `from` refs and pins are unchanged, and the provenance comment gains only a dated house-edit note.
15. `python3 scripts/check.py` passes, and `catalog.toml` is unchanged.
16. The Standards and Spec review of the diff is recorded, and every edit is traced to a run item. Benchmark answers and weakened approval or safety wording are not allowed.

## Verification plan

- Seams: the scorer is a pure function over `(findings, gold)`; tests cover the matching rule and the gate. The runner's exec adapter is tested with the fake `codex` binary from check 6. The fixture generator is tested by check 3. No new seams beyond these.
- Hook proof: check 2 with no model, then check 7 inside a Codex session.
- End-to-end: one manual run, its record read by the owner against the verdict table.
- House gates for the spec: `python3 scripts/check.py`, and the dispatch suite on Python 3.9 and the current interpreter.

## Ask-first boundaries

- Any step that spends Codex quota: Phase 0b, the seed run, and the candidate run.
- Installing SkillOpt or any other package. The install of SkillOpt at the pin needs owner decision 10 approved; nothing else is covered.
- Changing a fixture, label, the gate, the verdict numbers, or the ceiling after the seed run starts. A change starts a new run with a new approval.
- Editing hooks, `pi/house-guard`, `launch.py` or any file the Left to the builder list does not name.
- Pointing a rollout at a real repository, tracker or `~/.claude` state.
- Registering any app with devserve.

## Left to the builder

- Script layout, file names and the run record format, within the fields in decision 19.
- The exact wrapper prompt text, provided its output contract (decision 5) is unchanged between seed and candidate.
- The fixture bug families and the exact seeded defects, within the axis mix in decision 2.
- Test layout, and whether the fixture generator and the scorer live in one module.

## Decisions for the owner

(user) Resolved 2026-12-19 in docket question sk-q-afb9acc3ce26fd1e: the owner approved every recommendation below. Phase 0a goes ahead; Phase 0b and the run each come back for a separate approval (decision 9).

1. **Approve this spec** for Phase 0a only. Options: approve; approve with changes; reject. Recommended: approve Phase 0a, because it spends nothing and answers two of the three blockers.
2. **Fixture set.** Options: (a) 9 seeded fixtures (3 Standards, 3 Spec, 3 Risk) plus 3 clean controls, as in decision 2; (b) add a no-spec stop case, making 13 items. Recommended: (a). The no-spec case is a separate later item because it tests stopping, not review.
3. **Fixture home.** Options: (a) generated by a script from fixture specs committed under `evals/code-review/` in this repo; (b) a separate private repository. Recommended: (a). It keeps every fixture reviewable in this tree and adds no account or private repo name.
4. **Target model.** Options: (a) the model builds run on Codex (`gpt-6.3-astra`); (b) the Codex CLI default. Recommended: (a), if `codex exec` accepts it. Phase 0b confirms it, and (b) is the fallback if not.
5. **Optimizer.** Options: (a) `codex_exec` on the same account (no dollars, quota only); (b) the Anthropic API, capped. Recommended: (a). Option (b) breaks decision 14's no-dollars rule, so it needs its own approval.
6. **Quota ceiling.** Phase 0b measures the per-attempt quota. Options: (a) the owner sets an absolute number of the Codex usage window, shown in the Phase 0b result; (b) a multiple of the measured figure (1.5 × measured attempt quota × 30 + 3 × optimizer quota). Recommended: the lower of (a) and (b), set when Phase 0b reports. If the Codex output does not expose a usage figure, the run is not approved, because there is no way to enforce a ceiling.
7. **Hook failure policy.** If the house hooks do not block inside `codex exec` (check 7). Options: (a) stop the experiment; (b) run with a stronger confinement and hooks off, with a separate approval. Recommended: (a). A run without the hooks breaks the house safety contract.
8. **Gate numbers.** The 0.08 selection margin, the no-test-item-drops rule, and the 30-attempt and 3-call caps. Options: keep as written; change before the seed run only. Recommended: keep. Changing them after seeing scores is not allowed.
9. **Phase split.** Options: (a) Phase 0a runs on spec approval; Phase 0b and the rest each need a separate approval; (b) one approval covers all phases. Recommended: (a).
10. **SkillOpt install.** Install from source at the pin, in a virtualenv outside this repo, after Phase 0a's audit passes. Options: approve at Phase 0a; approve per install. Recommended: approve at Phase 0a, so the install is not a separate step.

## Later

- Wider adoption: `to-tickets`, `tight-spec` and `dispatch`, each with its own spec.
- Run strategies: multiple seeds, more epochs, more candidates, the slow update gated by selection.
- Scheduling and nightly SkillOpt-Sleep.
- The receiving-review half of `code-review`.
- A no-spec stop case in the fixtures.
