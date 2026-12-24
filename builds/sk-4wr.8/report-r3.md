## Summary

Check 4 failed in the offline Pi pair. The coordinator received the build question with chat closed, but refused to file it when the pull request read was skipped. Check 2’s original ticket reproduced the hold refusal. No approved-work hold was tested.

## Evidence

- Result: 4 FAIL (2026-12-17 15:22:06–15:23:03 UTC). With chat t2gd closed, `hc read t2gc` showed `<hc from="t2gf trtrial4-build">[tr-t3l question] Please ask the owner: Should the offline tr package use ZIP or tar.gz? Recommend ZIP for native extraction across platforms.</hc>` then `refused: Pull request read skipped.` `docket question ls` returned `[]` before and after. Chat remained `finished`. (`trial-evidence/4.log`)
- The coordinator ran `python3 ~/.agents/skills/dispatch/scripts/ask.py question tr-t3l --kind choice --title 'Offline package archive format' --ask 'Should the offline tr package use ZIP or tar.gz? The build recommends ZIP for native extraction across platforms.' --option ZIP --option tar.gz --recommend ZIP` (exit 1). `docket stalled --json` confirmed `"skipped":["Pull request read skipped."]`. No remote was configured. I did not bypass the refusal.
- Check 2 addendum (15:20:47 UTC): in the original scratch checkout, `docket ready --go --json` returned `[]`. `docket hold tr-uc3 --reason "Stopped on the owner's instruction 2d3219b05311" --waits-on owner` exited 2: `error: /tmp/claude-1000/s/742344700520/scratchpad/trial-sk-4wr8/trtrial/.git/docket: hold requires a ready approved ticket`. `docket hold --list --json` returned `{}`. Full stderr: `trial-evidence/2-hold.log`. No gate or push retry.
- Removed coordinator t2gc, chat t2gd and build t2gf. At 15:23:12 UTC `hc ls --all` and `herdr-app ls` filtered to the trial addresses, folder and space `trtrial4` both returned `[]`, exit 0 (`trial-evidence/4-cleanup.log`). Scratch `docket check`: `{"valid":true,"errors":[]}`.

## Merge Danger

No product diff or Try it. This run does not establish whether filing works with a successful PR read. Chat closure was not the reported reason for refusal.

## Review notes

- Standards: HEAD matches `0599ebe9bdf8fc727a8135bc35c2a176893e81e9`, three-dot diff empty. Only scratch setup commit `65c03de`; no code review target.
- Spec: matched the received request against the empty question list. Captured the hold refusal without granting Go or answering any question.
- Risk: no real ticket, service, shared configuration or publication changes. Evidence logs contain local terminal details; keep local.
