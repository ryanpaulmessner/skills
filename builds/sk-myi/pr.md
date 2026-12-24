## Summary

This is a research note on where factory builds wait, split into build, coordinator and owner time, with proposed cuts. It's the follow-up to the Pi build baseline (map sk-52z), which found that people-waits dominated the older builds.

```text
23 merged builds on 2026-12-19, 1,672 min (select -> end)
  build (agent work + its own gates)   72.4%
  owner: PR posted -> Approve          16.5%   median 3.8 min, max 52 (8 approvals in one 17-min batch)
  coordinator review                    6.0%   median 0.0, tail 16-38 min in four builds
  publish                               1.2%   five "base moved" reruns on 12-17 and 12-19
  merge                                 0.3%
owner question -> answer: median 2.8 min (23 answered questions on 12-19)
```

Tickets: sk-myi

## Evidence

Every number comes with the command that produced it, and both scripts are in the note's appendix. The note draws on:
- stage logs and Reviewed stamps for the 43 stage-logged builds in skills and docket
- `docket question ls --json` for both repos
- the coordinator's publish logs, for republishes

**Proposed cuts:** the note drafts five. One is filed so far: sk-ujc, publish retries on a moved base instead of rerunning every gate by hand. The other four need your call:
- **Gates before the report:** builds already do this.
- **Notify you when a PR is posted:** this is docket's screen to decide.
- **Start review on the report message:** worth about 0.4 min per build, which is low value.
- **Skip gate reruns on an unchanged head:** folded into sk-ujc.

**Limits:**
- Owner questions can't be split from build questions, because builds ask through coordinators.
- All of the data comes from one day.

Local transcript and scratchpad paths are replaced with placeholders for this public repo.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

It adds one Markdown note.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
