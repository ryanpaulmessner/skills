<!-- from: pstack:pstack/skills/principle-attack-the-premise/SKILL.md@850d7f2; premise test ported from e5136d8. -->
# Attack the Premise

**When:** Apply when two or more fixes that share one premise have failed the same gate.

When two or more fixes that share one premise have failed the same gate, suspect the premise, not the fixes.

**Why:** Each failure under a shared premise is evidence about the premise.

**Pattern:**
- **Write the premise down.** The premise is the one sentence that every failed fix assumed.
- Name an observation that would differ if the premise were false. Make the check rerunnable. If the premise predicts skew, count failures per actor across runs. For a suspected delay, trace whether the missing reply ever arrives, even after the deadline.
- If the evidence contradicts the premise, find what the failures share that it did not predict. If it supports the premise, trace why the condition arises and remove its cause. If the result cannot distinguish the cases, choose another probe.

**Stop** before the next fix until you have recorded the premise and the test result.

This principle is distinct from [Redesign from First Principles](redesign-from-first-principles.md), which rebuilds a design around a new requirement. It questions a fact the current design assumes.
