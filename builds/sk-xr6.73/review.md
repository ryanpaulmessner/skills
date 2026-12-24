# Review: sk-xr6.73 (head 887b89d, base a9b4954; coordinator t5c8, 2026-12-23)

Read: ticket and its owner instruction be16f2fb124e, brief, reports r1–r3, the diff (docket_contract.py, link.py, README, tests), docket's consumer_contract.rs and scripts/consumer_contract.py (read-only).

## Round 2 (1fae6a9)
Risk, Important: `link.py --apply` refused to link any skill when the docket check failed, so a missing or mismatched docket stopped skill updates. Sent back as round 3; fixed: linking runs first, the declaration is skipped with `link: launcher not declared: …` and exit 1, and the old declaration is kept.

## Standards
No findings. The contract check lives in one script with its own CLI. `link.py` calls it after linking.

## Spec
No findings.
- Strict check of every pickup value and every field dispatch reads, including `capacity.waiting[]`, `launching[]` and `granted[].admission`. Unknown version, pickup or field fails and names it.
- On pass, `--apply` writes `{version 1, issue_chat, executable}` (the owner's issue-chat instruction). `executable` is the resolved `coordinator-start` only when its `--help` lists `--issue`; otherwise `issue_chat: false`. The write is atomic, and `guard-hook.json` is never touched.
- Live: `docket_contract.py check` passes against installed docket 7a422b75.

## Risk
Merge dependency: docket's installer reader (`scripts/consumer_contract.py` `declaration_version`) accepts only a one-key `{version}` file, so it would count this file as missing. docket-1ph.15 fixes that. Don't merge or run `link.py --apply` until an installed docket reads the full shape.

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/1 fixed/0, plus one merge dependency. Verdict: publish; hold the merge for docket-1ph.15.

## Rounds 4 (5edc46e, e22e068, 184bbe8)
- The publish gate caught drift after PR 339: the declared list now covers `slot redeem` and `slot redeem --self`, the capacity `id` fields and the `stalled` fields.
- At docket's word, go-state's dead dict read on `stalled.skipped[]` was removed; the drift test still catches it if it comes back.
- Live check refuses only the four row `id` fields docket-nwi.54 adds.

No findings. Verdict: publish. Hold the merge until docket-nwi.54 and docket-1ph.15 are installed.
