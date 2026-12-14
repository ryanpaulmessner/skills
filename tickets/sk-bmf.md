---
id: sk-bmf
title: "dispatch: start approved work from the go queue within the build limit, in parallel"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 18, approved from the docket window."
---

docket now has go marks, a build limit and wake-ups (docket-dnc.30). The dispatch skill should use them, and follow the owner's rule of 2026-12-13: "handle merge conflicts like any software dev team would, and not block anybody".

## Acceptance
- [ ] Dispatch from ready reads the go queue and `docket capacity --json` before launching; go-marked work needs no second launch approval
- [ ] Ready, approved tickets launch in parallel; overlap in files is not a reason to wait; each brief names its siblings
- [ ] A wake-up line from docket is treated as a prompt to read state, not as an instruction
