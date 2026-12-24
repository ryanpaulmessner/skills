---
id: sk-xr6.22
title: "Publish's reused gate receipt is refused by approved and regate at an unchanged head"
type: bug
status: closed
priority: 1
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #275: approved and regate refuse a legacy reused receipt (tested != tip, no documents) naming the regate command, and regate --gate replaces it."
stage: "end"
---

## For you
When publish reuses a builder's gate receipt, approved and regate accept the receipt it writes, and print the merge command at the approved head.

## Why now
2026-12-19, foreman coordinator: on foreman fm-0v5.1 (PR 3, tested f6713c6, tip 962e09c), publish reused the builder receipt after its documents commit. The base hadn't moved, so its merge was a no-op. It wrote gates.json with 'tested' but no 'documents' key. Both approved and regate then refused with 'invalid gates or changed head', though the head was unchanged and approved. The coordinator set the receipt aside and reran regate with --gate, which passed. This is likely from sk-mar (PR 241, merged today), which lets a reused pass differ from the tested tree only at the recorded document paths.

## Touches
skills/dispatch/scripts/closeout.py: publish's gate_record on reuse (always record the documents paths, including when the merge is a no-op, or record tested == tip when no documents commit was made), and require_gates' reading of it. test_closeout.py: a CLI test for a reused receipt with a no-op base merge plus a documents commit, through publish → approved. The verify-merge-approval model, if ExactGates needs the case.

## Leaves alone
The rule that a reused pass may differ only at the exact recorded paths.

## How to check
The CLI test passes: publish reuses the receipt and approved prints the pinned merge. The verify-merge-approval check and mutants pass.

## Risk or cost
P1: every reused publish with no base move hits it, and the workaround reruns all gates.

## Visual change
No
