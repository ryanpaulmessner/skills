# Review: sk-xr6.81 (head 7abebd9, base 6dc28d3; coordinator t5c8, 2026-12-22)

Read: ticket, brief, the approved design-images answer, report, the diff (closeout.py, file-design-question.py, docs, tests). `git diff` adds no real owner name.

## Standards
No findings. One scanner and one push function shared by both paths; `clean_tree` split into `check_worktree` without changing its behaviour.

## Spec
**Important:** `capture_sources` makes the check read every changed tracked file in full, so mentions already on the base count. This repo's SKILL.md and AGENTS.md name the owner; a build with an evidence manifest that edits them would be refused with no way past. Check only added lines for tracked files; read untracked fixtures and reports in full.

## Risk
Rollout, not a finding: with `DISPATCH_OWNER_NAMES` unset, every manifest publish, design-images and design question in any repo refuses (as decided). The owner sets it locally before merge; the PR says so.

Findings: Standards 0/0/0, Spec 0/1/0, Risk 0/0/0. Verdict: fix round.

## Round 2 (head 3acfe68, coordinator t5c8, 2026-12-22)

Tracked changed files are checked only on lines the branch adds (`diff -U0`, new-side line numbers); untracked files, `.pi` fixtures, reports and the design pack are read in full. New tests on both paths went red at 7abebd9 and pass: an unrelated edit to a file that already names the owner publishes; a new mention is refused at its line with no remote ref moved. The diff adds no real owner name. Seven gates pass at 3acfe68. Findings: 0. Verdict: publish.
