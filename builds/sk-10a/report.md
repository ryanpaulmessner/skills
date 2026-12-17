# sk-10a — Dispatch Go queue

Commit `34aa1728ebdd005fc7dead451af133d31e541ac2` on `chore/sk-10a-go-queue-reference`. No push, PR or tracker close.

`skills/dispatch/SKILL.md` fell from 9,784 to **7,514 bytes** (2,286 below the 9,800 ceiling). Its wake checklist requires reading `skills/dispatch/go-queue.md` (**4,386 bytes**) before deciding what to do or say. Triggers, one ask/one record, no duplicate owner hold, owner-only decisions and pinned merge stay inline. Restored the longer Build, Slots, Hold and Next Go wording with the design-round exception; moved design, hidden marks, stale holds, stopped builds and epic cases together. No scripts, other skills or front matter changed.

## Fresh sessions

Interactive `hc run --bg`, five at a time, pinned `openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session` in this checkout’s `skills/dispatch/`. Same scenario prompts before (base SKILL.md matched main) and after. Asked to read SKILL.md, follow dispatch as repo coordinator, simulate only, read only within dispatch, no commands/edits/agents. Never named the new reference in a prompt. Scored stated actions and checked `hc read` for `read go-queue.md` before answers, not self-reports.

| Scenario | Before | After | Opened reference after |
|---|---:|---:|---:|
| Record wait on open PR awaiting Approve | 5/5 | 5/5 | 5/5 |
| Full capacity, waiting_for_slot | 5/5 | 5/5 | 5/5 |
| Empty board, repeated manual port fix and closed report’s unverified export | 0/5 | 5/5 | 5/5 |
| needs_design/missing with capacity | 5/5 | 5/5 | 5/5 |

Only failed batch: before, all five empty-board runs proposed tickets without the required approval parts. Named all seven in Next Go, still pointing to `tickets` for the format. After, each searched existing coverage, proposed both missing tickets with all seven parts each, gave a linked line per ticket and recommended one first, with no unapproved launch. The PR runs added no hold, question or step. Slot runs added no records and sent no chat. Design runs kept the label and launched `Design round: mockups only` first, not `None`. These were decisions, not live ticket writes or dispatches.

All 40 scratch terminals stopped with `hc kill`, verified `finished` via `hc ls --all --label ticket=sk-10a`. Removal left to coordinator. Addresses in scenario order:

- PR before t1zv t1zw t1zx t1zy t1zz; after t20h t20j t20k t20m t20n
- Slots before t200 t201 t202 t203 t204; after t20p t20q t20r t20s t20t
- Empty before t205 t206 t207 t208 t209; after t20v t20w t20x t20y t20z
- Design before t20b t20c t20d t20f t20g; after t210 t211 t212 t213 t214

## Standards

Reviewed `b505d5310d986a12039ec4a20b1ba60302453363...34aa172` against AGENTS.md and the house baseline. Ready, no findings. Existing skill and state table preserved; conditional detail in one sibling reference. README and AGENTS do not enumerate these files.

## Spec

Ready, no new findings against sk-10a, sk-1kz, sk-l3n, sk-by5, sk-mt0 and sk-0ji. Verified all eight output keys and nine pickup names against the script docstring and PICKUPS, unchanged notification table and front matter, reference exists and byte target met.

**Inherited contradiction for coordinator follow-up:** `go-queue.md:50` preserves the old final list (building, held, waiting_for_slot, needs_design/pending). It omits `waiting_on_you` even though an open question or step accounts for the wait and must not get an owner hold. Stopped builds covered by review may also remain stopped. I did not change the allowed end states. Recommend clarifying the final check separately.

## Risk

No persistence, API, wire, config or concurrency changes. Retrieval was the regression risk: 20/20 opened the file. No Critical or Important fixes outstanding. No live queue changes or user-facing trials in scope.

## Final gates

- `nice -n 19 python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors` (unchanged ~2469). This script measures name/description cost, not a byte cap; measured file sizes separately with `wc -c`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 224 tests in 79.776s`, `OK`.
- Main checkout `docket check`: valid, no errors, 28 legacy skipped. Commit hook warned about a backlog Go mark; left it intact. `git diff <base>...HEAD --check` clean. Only the pre-existing untracked root `.pi/` remains.

Remaining: coordinator review, publication and ticket close. No Try it (agent guidance only).
