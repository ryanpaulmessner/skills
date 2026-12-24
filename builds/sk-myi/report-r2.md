# sk-myi report, round 2: owner question wait and base-moved republishes

Status: complete. Round 2 fills the question → answer gap and corrects the republish fact. The brief's "three on 2026-12-19" is corrected to two.

## What changed

- `notes/2026-12-19-research-build-wait-split.md` (same single file as round 1):
  - New section **Owner question → answer** (docket question ls join, medians, spreads, open questions, and why owner vs build-to-coordinator can't be split).
  - New section **Base-moved republishes** (counts by day and ticket, with sources).
  - Fifth cut: publish rebases or retries on a moved base instead of failing after its gates.
  - Limits and method updated; the guard refusal is marked resolved, and both scripts are embedded in the appendix.
- Commits on `docs/sk-myi-wait-time`, on top of `5283253`:
  - `dfc8e72` docs(sk-myi): add owner question wait and base-moved republishes
  - `4fa17fb` docs(sk-myi): state the sk-sij republish fact neutrally
- Untracked scratch scripts `.pi/scratch/q_split.py` and `.pi/scratch/base_moved.py` (not committed; copies are in the note's appendix).
- No scripts, docs, tickets or docket records changed. Ticket status untouched.

## Evidence

### Owner question → answer

Commands:

```sh
cd ~/dev/utils/skills && docket question ls --json > /tmp/sk-myi/q-skills.json
cd ~/dev/utils/docket && docket question ls --json > /tmp/sk-myi/q-docket.json
READ_AT=$(date +%s) python3 .pi/scratch/q_split.py /tmp/sk-myi/q-skills.json /tmp/sk-myi/q-docket.json
```

- 572 distinct questions (skills 130, docket 442; deduped by id). 546 answered, 24 withdrawn (excluded), 2 open.
- Joined to cohort tickets (43 stage-logged, sk-myi excluded):

| Set | n answered | Median | IQR | Range |
|---|---|---|---|---|
| Joined, created 2026-12-19 | 6 | 4.9 min | 1.2–8.5 | 0.2–15.2 |
| Joined, any date | 7 | 2.8 min | 0.6–8.0 | 0.2–15.2 |
| All created 2026-12-19, any ticket | 23 of 28 | 2.8 min | 1.7–8.6 | 0.2–61.1 |

- Open at read time (about 11:00 UTC): docket-0my (choice, 85 min old), docket-a05 (text, 25 min old).
- Split by owner vs build-to-coordinator: **not possible from this data.** Every joined question's `asked_by` is a named coordinator terminal (`skills` or `docket`); none of the 42 build terminals in the cohort's loop records appears as an asker. Build `hc send` messages are not recorded in docket.

### Base-moved republishes

Commands:

```sh
grep -l "base moved" /tmp/claude-1000/s/131124438247/scratchpad/*publish*.log
grep -o 'failed at push [^:]*: base moved' ~/.claude/projects/-home-rpmessner-dev-utils-skills/23b19471-656d-4f7f-ad0f-2ee84c83d06b.jsonl | sort | uniq -c
python3 .pi/scratch/base_moved.py ~/.claude/projects/-home-rpmessner-dev-utils-skills/23b19471-656d-4f7f-ad0f-2ee84c83d06b.jsonl
```

- The scratchpad grep finds 4 files for 3 tickets: sk-hsb (2) and sk-xt9 (1), both dated 12-17, and sk-sij `sij-publish2.log` (12-19 07:35). The brief expected sk-hsb (2), sk-sij and sk-xt9; the dates show 3 of the 4 are 12-17.
- Coordinator transcript (`23b19471…jsonl`, tool results), deduped by (timestamp, branch): 6 distinct base-moved push failures.
  - 12-17: 3 (sk-hsb ×2, sk-xt9 ×1)
  - 12-18: 1 (sk-82s, `feat/sk-82s-resume`)
  - 12-19: 2 (`docs/sk-i4k.2-skillopt-spec` at 07:33:53Z; `fix/sk-sij-round-previous-terminal` at 07:36:00Z)
- sk-i4k.2: its publish log was overwritten by the rerun (`i4k2-publish.log`, 07:34, success). The failure is the coordinator's account, the 07:33:53Z tool result above.
- sk-sij on 12-19: the first publish (`sij-publish.log`, 07:16) failed at the factory stage-log gate, not on the base. The second (`sij-publish2.log`, 07:35) failed at push on a moved base after its gates passed. The third (`sij-publish3.log`, 07:53) pushed after the gates ran again.
- Other coordinator transcripts in that directory: 9 more events (12-16 1, 12-17 8), none on 12-19.

So the brief's "three on 2026-12-19 (sk-i4k.2, sk-sij twice)" is corrected to **two** on 12-19 (sk-i4k.2 and sk-sij, once each).

### Fifth cut

Publish rebases or retries on a moved base instead of failing after its gates. Expected saving: up to 17.8 min on sk-sij (about 1% of the 1,672 min wall); 0 min on sk-i4k.2 (stage log publish 07:33:50 → PR 07:34:04). Recorded in the note as a ticket draft.

## Review notes

Diff: note only, `5283253..4fa17fb`, one file. Ran the axes in this session, no subagents.

- Standards: note follows the research format; each new number has its command. No owner name, email, GitHub URLs or private repo names. Paths written with `~`. Pass.
- Spec: question → answer split is present (or stated as impossible, with the reason); corrected republish fact is present; fifth cut is present; other content unchanged. Pass.
- Risk: no code, persistence, wire formats, public APIs, shared config or concurrency. N/A.
- Critical or Important findings: none. One wording fix (republish line stated as a correction of the brief) was applied in `4fa17fb`.

Open or unverified:

- Owner question time is created → answered. Filing delay before `created` is not included.
- The sk-i4k.2 base-moved failure rests on the coordinator transcript only; its scratchpad log was overwritten.
- The 12-19 sk-i4k.2 retry time (14 s) is from the stage log alone, which does not show whether gates were rerun.
- Two open questions (docket-0my, docket-a05) are not answered; their waits are censored at read time.

## Guard refusal

Exact command (a heredoc writing `.pi/scratch/base_moved.py`):

```
cat > ~/dev/utils/myi-wait-time/.pi/scratch/base_moved.py <<'EOF'
…
EOF
```

Refusal, verbatim:

```
The guard could not tell where this script writes. Write the file with the file tool or split the command so the destination is a literal path.
```

The refusal stated an accepted form (file tool), so I wrote the file with the write tool. Nothing else was refused this round.

## Remaining work

- Coordinator: file the five cut drafts in the note's "Proposed cuts" section, in the main checkout.
- Coordinator: publish is the coordinator's call. This build did not push, open a PR or merge.

## Commit SHA(s)

- `dfc8e72` docs(sk-myi): add owner question wait and base-moved republishes
- `4fa17fb386e15d9f65712e507e7e349e34bafd73` docs(sk-myi): state the sk-sij republish fact neutrally (HEAD, gates passed here)

## Final gates

Recorded with:

```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-myi --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Output:

```
check_gate sk-myi: ok
gates docs/sk-myi-wait-time: ok
```

`builds/sk-myi/gates.json` tip `4fa17fb386e15d9f65712e507e7e349e34bafd73`; exits: check.py 0, unittest (system Python) 0, unittest (uv, Python 3.9) 0.

## Try it

Not applicable: no user-facing change (Design: None). No preview, server or walkthrough. This build started no terminals or child sessions, so there are no `hc kill` addresses to list.
