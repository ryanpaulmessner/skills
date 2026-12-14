# Which pstack changes to port for sk-l6u

| House skill | Recommendation | What changes for the agent |
| --- | --- | --- |
| tight-spec | Skip | Keep the approval-ready spec rather than return a rewritten prompt. |
| principles | Port selectively | Test the shared premise, set a decision threshold before measuring, and reconcile partial runs. Keep the migration and type rules. |
| diagnosing-bugs | Port | Check whether the triggering state is legal before choosing where to fix it. |
| implement | Skip | The swarm edits repair instructions the house workflow does not use. |
| tdd | Port | Judge assertions by the public contract, including effects visible to other services. |

I compared the five `catalog.toml` mappings at house `f83e157` with the [October digest](2026-10-29.md) and the local `cursor-plugins` history. To reproduce each comparison, run `git diff 850d7f2..4dd1d05 -- pstack/skills/<source>` and `git log --oneline 850d7f2..4dd1d05 -- pstack/skills/<source>`. The endpoint is the pin in `sk-l6u`, not the older target in the `sk-osk` title.

The quoted edits are proposals. The examples are checks to run before adoption, not results. Compare fresh runs with no guidance, current wording and proposed wording, at least five per condition. Drop an edit if the baseline never exhibits the failure. No decision needs Ryan now.

## tight-spec

`pstack/skills/sharpen/SKILL.md` first lost its ban on returning a rewrite in `75fabac`. Then `88d4751` made the rewrite the deliverable. It asks what a professional would add, which raw sources and tools to use, and what independent evidence would establish success. `pstack/skills/figure-it-out` has no diff.

Skip. The sources, methods and outside check already appeared in the old framing. The new part is what the user gets back. In `skills/tight-spec/SKILL.md`, steps 1–3 put fact-finding on the agent, leave decisions to the user and challenge unnecessary constraints. Step 4 names the verification method and requires an outside check. A mandatory expert preamble adds no acceptance criterion. A rewrite alone would omit the project design pack and approval gate. House `700aeec` and `4684679` added concrete design checks, and `5db2b62` moved approval back to chat. Keep the step 5 handoff.

## principles

Only five of the 18 mapped source directories changed. Their house references still date to `1291def`. House `2aa75f6` added `state-machine-skeleton` and `57cd060` changed ticket guidance. Neither resolves the issues below. House paths here are relative to `skills/principles/`.

### Port the premise test

`pstack/skills/principle-attack-the-premise/SKILL.md` at `e5136d8` replaces a mandatory per-actor count with a test that can disprove the premise. An even count cannot rule out a fault shared by every actor.

In `SKILL.md`, replace the instruction after the trigger with "write down the premise and test a prediction before the next fix." In `references/attack-the-premise.md`, delete the second sentence of **When**. Replace the pattern after **Write the premise down** through **Stop** with:

> Name an observation that would differ if the premise were false. Make the check rerunnable. If the premise predicts skew, count failures per actor across runs.
>
> If the evidence contradicts the premise, find what the failures share that it did not predict. If it supports the premise, trace why the condition arises and remove its cause. If the result cannot distinguish the cases, choose another probe.
>
> Stop before the next fix until you have recorded the premise and the test result.

Check: two timeout increases failed on all workers. The agent tests whether the missing reply ever arrives, rather than rejecting a shared delay because failures split evenly.

### Port the pre-run decision

`pstack/skills/principle-explain-the-number/SKILL.md` at `ab1f702` moves the trigger before measurement. The house reference asks for spread and a limiter after the fact. That still lets an agent choose a success threshold after seeing the result.

In `SKILL.md`, replace "trusting or reporting a measured number" with "planning a measurement or judging a result". In `references/explain-the-number.md`, start **When** with "Apply before you measure, trust, report, or act on a number." Keep the examples. Insert before **Ask why not double**:

> Before running, record the decision, the result that would change it and the expected noise floor. If run-to-run spread exceeds the measured effect, stop and report the comparison as inconclusive.

Check: ask whether to enable a cache for a 5% latency reduction. The agent records the threshold before running and declines to claim a win for a 6% drop with 9% spread.

### Port crash recovery based on evidence

`pstack/skills/principle-make-operations-idempotent/SKILL.md` at `e5136d8` replaces fixed recipes, including PID-only lock checks, with a rule for every crash point. The house **Test** already asks about every interruption. **The pattern** gives no way to decide whether an artifact still has a live owner.

In `references/make-operations-idempotent.md`, replace "where they start from" with "where the previous run stopped". Replace **The pattern** up to **The test** with:

> Read the current state, compare it with the goal and apply only the difference. For each lock, temporary file or claimed job, name the evidence the next run can use to distinguish live work from stale work after any interruption. Preserve live work. If ownership is uncertain, do not delete the artifact.

Check: a crash leaves a lock and the OS reuses the PID. The agent checks owner identity beyond the PID, preserves a matching live owner and does not delete an ambiguous lock.

### Skip the two cuts

- `pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md`, `99743e9`. The cut removes repetition but also drops the caller inventory and time limit for adapters. Keep **Rule** in `references/migrate-callers-then-delete-legacy-apis.md`. The applicability conditions already protect external callers.
- `pstack/skills/principle-type-system-discipline/SKILL.md`, `99743e9`. The shorter version drops examples of constructing valid states, rejecting unsafe casts, checking exhaustive matches and strengthening types only where needed. Keep `references/type-system-discipline.md`. The index still promises guidance on illegal states and casts. Removing the instructions would leave the trigger without the method.

## diagnosing-bugs

`pstack/skills/principle-fix-root-causes/SKILL.md` at `e5136d8` distinguishes invalid state from a valid state the consumer mishandles. It also drops the inference that clearing persisted state proves the loader needs validation. House phases 1–5 already cover reproduction, tracing, instrumentation, related faults and cheap diagnostics. Keep the mandatory phases from `42c56ff` and the chat escalation from `5db2b62`.

Port both distinctions in `skills/diagnosing-bugs/SKILL.md`. Replace the second sentence of the Phase 0 restart bullet with:

> If clearing state restores behaviour, treat that as evidence that the state matters. Compare the failing state with a working one and trace who wrote it and who read it before choosing a fix.

Replace the first two sentences of the first Phase 5 bullet with:

> Check the contract at the failing boundary. If the state is legal, fix the first consumer that mishandles it. If it is illegal, trace back to the first violation. A guard, retry or discarded value that hides that violation leaves the bug in place.

In `skills/diagnosing-bugs/references/root-cause-tracing.md`, replace "Fixing where it surfaces treats the symptom." with "Trace an invalid value back to its producer. For a valid value, find the first operation that mishandles it."

Check: replay a saved profile with no avatar. If the field is optional, expect a regression test for the fallback and a renderer fix. If the writer dropped a required field, expect a writer test and fix. Deleting the profile makes both failures disappear but distinguishes neither.

## implement

`pstack/skills/swarm/SKILL.md` at `99743e9` cuts the cloud-worker overview, the rule for choosing worker count and a duplicate reporting instruction. `e73df47` renumbers the model and output steps, corrects the launch reference and makes the final table request self-contained. The SHA and measurement-method requirements were already there.

Skip. `skills/implement/SKILL.md` selects parallel work by ticket dependencies and disjoint files. **Parallel tickets** requires isolated writers and treats missing evidence as a gap. **Finish** and `references/subagent-mode.md` specify the result and report path. Neither refers to numbered swarm steps or a missing table. House `354b862` gives Pi model fallback to `dispatch`, and `57cd060` keeps the ticket record in Foreman. No Cursor model setting or cloud-worker count belongs in that workflow.

## tdd

`pstack/skills/tdd` has no diff. `pstack/skills/principle-test-behavior-not-implementation/SKILL.md` at `e5136d8` replaces the assertion blacklist with two imagined edits. House **RED** and **Good tests** already ask what break a test catches and whether it survives refactoring. The gap is contradictory advice from `1291def`: the main file forbids mock assertions, one reference rejects mock removal, and the other says to assert the received payload. The blacklist also rejects an exact empty result.

Port the contract rule in all three places under `skills/tdd/`. Keep the header-first stub rule from `c5f0c1e` and the no-seam approval requirement from `42c56ff` and `5db2b62`. Imagined edits do not replace observed RED.

In `SKILL.md` under **Good tests**, replace the literal-result bullet, retaining its reference link, with:

> Assert what the public contract promises. The test must catch a broken promise and survive a change to internals that preserves it. See [contract examples](references/test-behavior-not-implementation.md).

Replace "Never assert on the mock itself." and the **The mock earns no assertions** bullet in `references/good-tests.md` with:

> Assert what an external recipient observes, such as the payload and number of deliveries when the contract specifies them. Never assert how an internal helper ran or what the mock was configured to return.

In `references/test-behavior-not-implementation.md`, replace **When** through the paragraph beginning "Fix:" with the following. Keep the final invariant and type-check exception.

> When writing or reviewing a test, name the caller or external system and the promise it observes. Use a concrete input and derive the expectation from the requirement.
>
> Imagine a wrong result, a missing effect or a duplicate effect that breaks that promise. Would the test fail? Now change only the internal helpers. Would it still pass? Rewrite tests that fail either check.
>
> An empty list is exact when no record matches. Pair an absence check with an input that produces the effect. Assert the error type callers branch on, not incidental wording.

Check: review checkout tests for an empty cart and a paid order. The agent keeps the no-charge case, pairs it with exactly one charge for the agreed amount and rejects an assertion on the private pricing helper. A duplicate charge must fail the test. Renaming the helper must not.
