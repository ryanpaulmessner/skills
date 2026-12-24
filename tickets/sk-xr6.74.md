---
id: sk-xr6.74
title: "Redeem every slot grant through docket before a build starts or a turn is sent"
type: chore
status: closed
priority: 1
parent: sk-xr6
blocked_by: ["docket-nwi.33"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-23
close_reason: "Merged in PR 339: every build start redeems its docket grant first."
stage: "end"
---

## For you

Every build start and finishing turn takes its slot through docket, so two coordinators can no longer both start on the same free slot and push the machine past its build limit.

**What changed in docket**

docket-nwi.33 (accepted 2026-12-22, queued to publish): `docket slot redeem TICKET JOB GRANT_ID --json` consumes the exact live grant in every ranked project, not only in collision-enforced ones. The calls dispatch must make are in the "Remaining work" section of `builds/docket-nwi.33/report.md` in the docket main checkout.

**Wanted**

- Before `hc run` or a finishing turn (fix round, resume, review send), `launch.py` calls `docket slot redeem TICKET JOB GRANT_ID --json`, with `JOB` and `GRANT_ID` from `granted[].job` and `granted[].id` in `docket capacity --json`.
- On success it checks `state=launching` and that `launch.ticket`, `launch.job` and `launch.id` match, labels the terminal `docket.launch=<launch.id>`, and starts from `launch.admission.tip` only when that is present.
- It keeps the pre-command receipt and reconciles an uncertain reply against `launching[].id` and Herdr. It calls `docket slot launch-failed TICKET GRANT_ID --json` only when no start occurred and none can still occur.
- `--self` starts redeem with `--self` and check `state=running`, `job=self`, `ticket` and the top-level `id`.
- The bypass for grants without `admission` (launch.py `grant is None or 'admission' not in grant`, around line 1543) goes.
- Hand sends to a live build on a `resume` grant go through the same redeem (today the coordinator sends with `hc send` and nothing consumes the grant).

## How to check

- CLI tests with a fake docket: a grant without `admission` is redeemed before the terminal starts, and the terminal carries the `docket.launch` label; a refused redeem starts nothing; an uncertain reply reconciles against `launching[]`; `launch-failed` is called only when no start happened.
- On this machine after docket-nwi.33 is installed: start a build on a fresh grant and see `docket capacity --json` list it under `launching` and then `running`, with no "Started without a slot grant" warning.

## Visual change

No
