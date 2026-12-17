# sk-nb2 build report

Branch `docs/sk-nb2-readme` in `/home/rpmessner/dev/utils/skills-readme`, base `051c0dcf1c5ed84e2359d8b9238bdc5bc649efcb`.

- `e75980b7abcf6c34d203f9f637fe892a81cfbd22` adds README.md and the catalog check in scripts/check.py. The introduction and workflow explain how the skills fit together before the task index. The index links directly to all 68 skills, grouped by purpose. The remaining sections follow the order a new maintainer needs: install, change and check, review upstream, find build records. The top links skip the index for returning readers.
- `044ac3af83b48e290b9a1a93b27b7cd702e09140` adds the rule once, in skills/dispatch/SKILL.md, Close out step 7. This is where the coordinator supplies the close reason. The front matter didn't change.

> **At epic close only**, before closing the last child and the epic, review the whole epic against the repo's README. Create it if missing. Update it for any change readers need to know about. If the existing README needs no update, say why in the epic's close reason.

## Verification

README commands run from the worktree:

- `python scripts/link.py`: 136 proposed actions, dry run. Both target directories already existed. No apply, relink, or harness configuration changes.
- `python scripts/check.py`: `68 skills, always-on ~2468/2500 tokens, 0 errors` before both commits.
- `docket check`: `{"valid":true,"errors":[]}`. Commit hooks passed.

Other checks:

- `python scripts/sync.py --help`: exit 0. No fetch, ticket creation, or pin changes.
- `python -m unittest discover -s skills/dispatch/scripts`: 21 passed.
- `python -m unittest discover -s skills/devserve/scripts`: 10 passed, 33 opt-in integration cases skipped.
- `python -m unittest discover -s scripts`: 1 passed, mocked ticket API.
- `node pi/house-guard/test.ts`: `all ok`.
- `git diff --cached --check` passed on each commit. A Python link check found no missing README paths or anchors. The new gate failed before README creation, then rejected missing, unknown, duplicate, and misdirected skill entries in separate in-memory probes. It checks names and destinations, not prose meaning.
- `rg -il 'epic.*README|README.*epic' skills -g SKILL.md` returned only skills/dispatch/SKILL.md.

## Limits and review

The old step allowed evidence-only closure in every case. Manual walkthrough of the new conditional: an earlier child that changed CLI usage requires an update even when the final child only added tests. An absent README requires creation even for internal work. An internal refactor with a current README requires a reason in the epic closure. Ordinary child and standalone ticket closures are unchanged. No independent model trials: the brief forbids child agents and Jev reported `TypeSafe Jev is not configured`. Ryan's README review remains open.

No push, PR, or ticket edits. The pre-existing untracked `.pi/` remains untouched. No tracked worktree changes remain.