---
id: sk-xr6.49
title: "Stage-log model still forbids a restart with commits, which launch.py now allows"
type: bug
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: sk-zss.4
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 295 at 9b6e6ba: the owner maintenance pass on the stage-log model committed unchanged and merged with the abandon action; check exits 0 with only known findings sk-xr6.56 and .57; 16 of 16 mutants caught. Guard mutant follow-up is sk-xr6.60."
stage: "end"
---

## For you
The stage-log model check tests the restart rule dispatch really uses, so a break in that rule is caught instead of passing unseen.

## Why now
2026-12-21, sk-zss.4 build. FactoryStageLog.tla's Restart action still requires that the build has no commits. sk-xr6.31 (e98c6af, merged) lets launch.py restart a build whose HEAD has commits descending from the recorded base when no report exists. The model was green before and after, so it is green on a rule the code no longer has. Also, sk-xr6.38 and sk-xr6.42 reported that the checkers' documented sync pins predate later dispatch changes.

## Touches
.claude/skills/verify-factory-stage-log: the Restart action's guard in FactoryStageLog.tla, tables.py if it carries the guard, mutants.py (a mutant for the new guard), known-findings.txt and the sync marker in SKILL.md. Run the maintain-formal-verification pass the skill describes for the commits since its marker.

## Leaves alone
launch.py restart's behaviour. The verify-merge-approval model, unless the same pass shows drift there; report it, do not fix it here.

## How to check
check.py and mutants.py pass, and a mutant that restores the old no-commits guard is caught. The sync marker names the commit the model was checked against.

## Risk or cost
Small. Model and its checker only.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: owner step sk-s-37a84d5fc8ff9836 done. Verified in the main checkout: check.py exits 0 (only the known findings), mutants all caught, sync commit now 07ac1ce. The model update (incl. the Restart rule) is uncommitted on main and saved as builds/sk-xr6.49/model-update.patch; this ticket's build now only applies, checks, commits and gates it. Two code bugs it found are filed separately.
