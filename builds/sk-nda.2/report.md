# sk-nda.2 — ready for coordinator review

Commit `4233302e73399ee85ad6df820050029996731666` on `docs/sk-nda.2-question-rounds`, reviewed against `8706bd536628df1b4098380d92c62c229132455d`.

Previously neither skill specified how to file a round. `skills/tight-spec/SKILL.md:49–55` now uses the brief/owner's routing or existing docket replies as the observable signal. Build sessions send the round to the coordinator. File one text question with numbered independent questions and recommendations in `--ask`; dependent questions wait. Added dated provenance. Per t75's scope correction, `skills/flow/SKILL.md:51` points both interviews to this rule instead of editing adopted `grilling`.

## Standards
Ready. Avoided the adopt-mode conflict by using flow. No open findings. Frontmatter unchanged; no catalog edits.

## Spec
Ready. No missing or extra changes under revised scope. Live instructions compared with base:
- tight-spec before: “**One question at a time.**” After: “**In chat, ask one question at a time.** For `grilling`, keep its live rounds.”
- grilling before and after (byte-identical): “Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.”
- flow before: “Spec interviews and grilling stay conversational.” After: “Live spec interviews and grilling stay conversational. Outside chat, send each round as one docket question (see [tight-spec §3, Docket rounds](../tight-spec/SKILL.md#3-interview)).”

## Risk
No shared config or hooks changed. Static comparison against base and link check: `PASS: unchanged frontmatter and grilling; pointer resolves; one filing rule`. No open findings. Standalone grilling still relies on flow for the house rule. No fresh-agent runs or live question creation; t75 approved static verification.

## Final gates
- `rg -n 'docket question' skills/tight-spec skills/grilling skills/flow`: tight-spec:54 (rule), flow:51 (pointer).
- `git diff --check 8706bd536628df1b4098380d92c62c229132455d...HEAD`: exit 0, no output.
- `python3 scripts/check.py`: `68 skills, always-on ~2468/2500 tokens, 0 errors`
- `docket check` in main checkout: `{"valid":true,"errors":[]}`

Remaining: coordinator verification, publication and ticket close. Ticket in progress. Pre-existing untracked `.pi/` left untouched.
