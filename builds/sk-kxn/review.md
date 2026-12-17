# sk-kxn review

Base: 25637f8c1a35d82397b21e22af1f874060f3784c. HEAD equals base; reviewed the explicitly requested uncommitted build diff (`git diff <base> -- skills/dispatch skills/implement`). No commits or subagents.

## Standards

Read root AGENTS.md, writing-for-agents and its reference files, and code-review standards-baseline. No additional local standards files found.

No Critical or Important findings. Footer parsing is a pure presentation adapter, not a new orchestration state machine. The two comments document the external footer contract. Tests exercise the shell CLI through fake tmux in both targeting modes. Both skill edits keep Pi model policy in dispatch and preserve non-Pi guidance.

Declined to judge: historical ticket text and unrelated research/model cost estimates (not operational policy); no upstream provenance changes required for own dispatch or existing merged implement.

Verdict: Ready. Standards findings: 0.

## Spec (run after Standards)

Compared each brief requirement and sk-kxn acceptance item against the working-tree diff and evidence. Default/billing/complex-slice rules retained; same-session Opus fallback, hold precedence, board progress, reset handling, three-round Fable transition and verified switch/pin instructions now share one section. LIMITED and close-out link there. Implement's conflicting Pi tier and review-stop guidance now point there. LIMITED exposes visible provider/model with tests in both modes, preserving its exit status and error line.

No Critical or Important findings. Open coordinator item: Pi lists Fable 5 and 5.1 but no 5.2; the policy explicitly leaves the 5.2 ID to fill instead of inventing it. This is the brief's unavailable-model escape hatch, not permission to substitute 5.1.

Declined to judge: changes to external handoff/memory/slice-loop (forbidden here); real provider billing/exhaustion (no provider request needed for command switching).

Verdict: Ready. Spec findings: 0; one disclosed model-catalog dependency.

## Risk (stdout compatibility, after Spec)

The extra LIMITED fields are diagnostic only: status 5 and the following error line remain stable; missing identity retains the original bare LIMITED. No automated exact-line consumers found in this repo. Proof level 4: the CLI suite passes 75 tests, including both window/pane modes, Astra/Opus identity, absent provider, ignored prose, old limits, DONE precedence and target isolation. The scratch TUI proved the observed footer and model/pin commands (level 5 for that UI interaction, not real provider fallback).

External consumers comparing the whole first line to `LIMITED` need to use exit 5 or the first token; none could be audited outside this repo. Narrow/custom footers deliberately carry no identity and the policy requires inspection. A user changing models concurrently with detection could make the visible current model differ from the error's originating model; this helper reports current UI identity, not historical provider-message metadata.

Declined to judge: external exact-string consumers and enabled deployment status of the separate foreman-wait extension.

Verdict: Ready. No confirmed Critical/Important risks. Before integration, rerun the documented full suite with a canonical scratch TMPDIR and Git discovery ceiling.
