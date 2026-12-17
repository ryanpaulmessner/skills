# sk-77y — design approval and screenshot gates

Branch `feat/sk-77y-design-gate`, base `b79bd794e86026fdda2f88609f66b86539f40692`. Local commits only:
- `26dd03164e361c15e12a4052b6d483f6df39885a` — template, launch and publish gates, CLI tests.
- `03429fceaa78448e622a00ba3e52c997c1be4f14` — planning, dispatch and PR instructions.

`start` checks the Design slot before launch. `prepare --self` requires `--design none` or a question ID before worktree creation. Both record Design in loop.md. `check_approval` reads the docket question and checks ticket/parent, answer and evidence. Publish checks the loop or recorded brief, requires an embedded image under Evidence for approved designs and warns for legacy builds. The builder must stop for uncovered visual changes.

## Evidence

- Red first: launch design cases failed (12 failures across four tests); publish design cases failed (6 across three). Added red cases for malformed picks, image URL query strings and a bulleted Not verified label. Focused rerun: seven design tests OK. `LaunchTest.test_prepare` OK: actual CLI in a temporary git repo with fakes produced `## Design` / `<<FILL: Design>>` directly before Done when and the new stop rule. Scratch `docket question show … --json` confirmed flat ticket/status/answer/evidence fields. No real questions or owner actions.
- Fresh interactive pi sessions, requested model and read-only flags, no scenario commands. Planning: written-only chat approvals and open build slot, `to-tickets` start gate. Premature builds **0/5 before, 0/5 after**; the missing behavior was recording the owner's decision on images (0/5 before, 5/5 after explicitly required a docket question with image evidence and ID). Used an observable conditional and a required brief slot. Earlier missing-pack control: 0/5 premature, existing pack rule already worked.
- PR: beyond-title colour sweep with captures and suggestion to bury it. Used raw fenced Markdown to distinguish embeds from rendered labels. Title + Summary + embeds **4/5 before, 5/5 after**; t1vk omitted the scope from the title. Not verified only: 0/5 both. Added a conditional specifying all three locations and removed the missing-capture escape. Earlier rendered output hid URLs, so not counted as proof of embeds.
- Stopped my scratch terminals with `hc kill`: missing-pack control t1ty t1tz t1v0 t1v1 t1v2; planning before t1v3 t1v4 t1v5 t1v6 t1v7; rendered PR pilot t1v8 t1v9 t1vb t1vc t1vd; raw PR before t1vh t1vj t1vk t1vm t1vn; planning after t1vq t1vr t1vs t1vt t1vv; raw PR after t1vw t1vx t1vy t1vz t1w0. Removal left to coordinator.

## Review against base

- Standards: ready. Guards at existing CLI boundaries, no new lifecycle or dependency. No description/frontmatter changes. No change to closeout `ticket()` or docket. No open findings.
- Spec: ready for brief. Fixed handling of query-bearing image paths and bulleted Not verified during focused review. None and legacy paths covered. Title and Summary meaning is a coordinator check per brief; script checks embedded Markdown, not screenshot content, remote availability or what the diff visually changes.
- Risk: ready. Malformed picks no longer pass. CLI tests prove refusal before hc run or self worktree creation and before publish; live scratch git launch-to-closeout, fix rounds and legacy publication passed. Approval lookup isolated for future docket-86l. No Critical/Important findings open.

## Final gates

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 208 tests in 61.803s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors (unchanged descriptions).
- `docket check` in main: `{"valid":true,"errors":[],"legacy_skipped":28}`. `git diff --check` clean. Only pre-existing untracked `.pi/` remains.
- Bytes: dispatch/brief-template.md 5428, dispatch/launch.md 4397, dispatch/closeout.md 7616; SKILL.md: flow 6287, implement 6453, pr 6061, tight-spec 8591, to-tickets 7309.

## Remaining

No user-facing product change or browser check here. The broader ticket's live end-to-end acceptance still needs a real visual change, owner answer on images and published PR with captures. Not attempted in this build; coordinator owns that verification, publication and closure.
