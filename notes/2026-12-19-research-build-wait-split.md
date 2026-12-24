# Build wait split: coordinator time vs owner time

Ticket: sk-myi. Date: 2026-12-19. Historical pass only: no builds re-run, no model calls, nothing changed. Follows `notes/2026-12-19-research-pi-build-baseline.md` (sk-52z.1), which found waits on people at 44% of wall time in the pre-stage-log cohort.

## Answer

- Across 23 merged stage-logged builds (1,672 wall minutes), **owner approval is 16.5%** and **coordinator-side time is 7.5%** (review 6.0%, publish 1.2%, merge 0.3%). Building is 72.4%.
- Medians are small. The owner's Approve has a median of 3.8 min after the PR is posted, but the spread is 1.3–22.8 min (IQR) with a max of 52.1 min. Most of the owner time is in one batch: eight approvals between 05:58 and 06:15 on 12-19 waited 1.2–52.1 min (223 min total).
- Coordinator reaction is already fast. Report to review start is 0.4 min (median). Review to publish is 0 min for most builds, with a tail of 16–39 min in 4 builds. Publish to PR posted is 0.1 min median and 17.8 min in one build.
- Base-moved republishes, corrected: **two on 2026-12-19, not three** (sk-i4k.2 at 07:33:53Z, sk-sij at 07:36:00Z). sk-sij had one base-moved failure on 12-19; its earlier 07:16 publish failed on a gate, not on the base. Source: the coordinator transcript (see Base-moved republishes). The build records never record republishes.
- **Owner question → answer:** median 4.9 min over the 6 answered questions created on 12-19 about cohort tickets (IQR 1.2–8.5, range 0.2–15.2). Two are still open at read time. Build-to-coordinator questions can't be split out: no question's asker is a build terminal (see Owner question → answer).

## Data

| Source | Use |
|---|---|
| `builds/*/loop.md` in `skills` (20) and `docket` (23) | `- Stage log:` transitions and `- Reviewed:` stamps |
| `builds/*/gates.json` | gate completion times (`time` per gate) |
| `builds/*/gate-fail-*.log` | count of gate failures per build |
| `builds/*/report.md` mtime | report written time (used only when it is at or before the Reviewed stamp; see Limits) |

Population: the 43 loop records with a `select` stage entry (all started 2026-12-19). `sk-myi` is excluded. Four siblings (sk-f6d, sk-xr6.5, sk-xr6.10, sk-i4k.3) were read, not touched. Two siblings in this set (sk-xr6.5, sk-i4k.3) have merged; sk-f6d, sk-xr6.10 and several others have no Reviewed stamp yet.

Phase mapping from the brief's split, using the stage log:

| Brief phase | Measured as |
|---|---|
| report → review start | report mtime → Reviewed stamp |
| review → publish | Reviewed → `review → publish` stage |
| publish → PR posted | `publish → merge-approval` stage |
| PR → Approve | `merge-approval → integrate` stage (the owner's Approve recorded by the coordinator) |
| Approve → merge | `integrate → close-out` stage |
| owner question → answer | `docket question ls --json`: `created` → `answered`, joined by `ticket` |

Note that the stage log writes `build → review` and `review → publish` in the same second, so "review" is measured from the Reviewed stamp to the publish stage, which is when the coordinator begins publishing.

## Medians (minutes; factory cohort; n = builds with both ends of the interval)

| Phase | n | Median | IQR | Range |
|---|---|---|---|---|
| build: build stage → Reviewed | 30 | 58.8 | 40.0–65.0 | 16.4–157.1 |
| report → review start | 26 | 0.4 | 0.3–0.6 | 0.2–8.8 |
| review: Reviewed → publish | 30 | 0.0 | 0.0–0.0 | 0.0–38.5 |
| publish → PR posted | 32 | 0.1 | 0.1–0.1 | 0.1–17.8 |
| owner: PR posted → Approve | 26 | 3.8 | 1.3–22.8 | 0.5–52.1 |
| merge: Approve → merge | 26 | 0.1 | 0.0–0.3 | 0.0–0.7 |

Open at the time of the read (PR posted, no Approve): docket-0hl, docket-0my, docket-40o, docket-6ij, docket-nwi.10, sk-i4k.4. They are excluded from the owner medians. Thirteen records have no Reviewed stamp (in progress or untracked), so the review medians cover 30 builds.

## Wall-time share (23 merged builds with a Reviewed stamp)

| Segment | Minutes | Share |
|---|---|---|
| build | 1210 | 72.4% |
| review (Reviewed → publish) | 101 | 6.0% |
| publish (publish → PR posted) | 20 | 1.2% |
| owner (PR posted → Approve) | 276 | 16.5% |
| merge (Approve → merged) | 5 | 0.3% |

Total: 1,672 min (select → end). The remaining 3.6% is report → Reviewed and retire, which this table does not split.

## Where the time goes

- **Owner batch.** Eight Approves landed between 05:58 and 06:15 (docket-a03 52.1, docket-2hu 51.2, docket-qih 47.1, docket-bc4 25.9, docket-2up 23.8, docket-j7g 11.0, docket-pvj 10.6, sk-i4k.1 1.2). The PRs had been posted from 05:05 to 05:58. Waits are PR-posted to Approve, so most of this is the owner's, not the coordinator's.
- **Review window with gates.** `gates.json` has a gate entry inside the Reviewed → publish window for six builds (docket-0my, docket-bc4, docket-odc, sk-d4n, sk-i4k.2, sk-sij). Their window is 5.0–38.5 min. In the other builds, gates ran before the Reviewed stamp (47 gate entries before Reviewed across the cohort).
- **Publish tail.** sk-sij: publish → PR 17.8 min, with two gate-fail logs (unittest failure at 06:37; factory stage-log check at 07:16). Only sk-sij has a publish gap over 0.2 min.

## Owner question → answer

Read: `docket question ls --json`, run from `~/dev/utils/skills` (130 questions) and from `~/dev/utils/docket` (442). Deduplicated by id: 572 questions, 546 answered, 24 withdrawn (excluded), 2 open. Joined on `ticket` to the 43 stage-logged cohort tickets (sk-myi excluded). Script and commands are in the appendix.

| Set | n answered | Median | IQR | Range |
|---|---|---|---|---|
| Joined to cohort tickets, created 2026-12-19 | 6 | 4.9 min | 1.2–8.5 | 0.2–15.2 |
| Joined to cohort tickets, any date | 7 | 2.8 min | 0.6–8.0 | 0.2–15.2 |
| All questions created 2026-12-19, any ticket | 23 of 28 | 2.8 min | 1.7–8.6 | 0.2–61.1 |

The 2026-12-19 joined set has 8 questions: 6 answered, 2 open. Open at read time (about 11:00 UTC): docket-0my (choice, 85 min old) and docket-a05 (text, 25 min old). Joined questions by kind, all dates: choice n=4 median 1.8 min; design n=2 median 11.1 min; text n=1 0.5 min.

**Owner vs build-to-coordinator split: not possible from this data.** Every joined question's `asked_by` is a named coordinator terminal (`skills` or `docket`). None of the 42 build terminals in the cohort's loop records appears as an asker, and build `hc send` messages are not recorded in docket. Created → answered is the owner-side wait from filing to answer; it does not include time before filing.

## Base-moved republishes

Source: the coordinator transcript `<coordinator-transcript>.jsonl`, counting tool results that contain `failed at push <branch>: base moved` (script in the appendix). The scratchpad publish logs agree for the logs that still exist. The grep `grep -l "base moved" <coordinator-scratchpad>/*publish*.log` finds 4 files for 3 tickets, all but one from 12-17.

| Day (UTC) | Events | Tickets (branch) |
|---|---|---|
| 12-17 | 3 | sk-hsb ×2, sk-xt9 ×1 (scratchpad `hsb-publish*.log`, `xt9-publish.log`, dated 12-17) |
| 12-18 | 1 | sk-82s (`feat/sk-82s-resume`) |
| 12-19 | 2 | sk-i4k.2 (07:33:53Z), sk-sij (07:36:00Z; scratchpad `sij-publish2.log` 07:35) |

- sk-i4k.2: its publish log was overwritten by the rerun (`i4k2-publish.log`, 07:34, success). The failure is the coordinator's account, a tool result at 07:33:53Z.
- sk-sij: `sij-publish.log` (07:16) failed at the factory stage-log gate, not on the base. `sij-publish2.log` (07:35) failed at push on a moved base after its gates passed. `sij-publish3.log` (07:53) pushed after the gates ran again.
- The other coordinator transcripts in that directory have 9 more events (12-16 1, 12-17 8) and none on 12-19. Those are outside the cohort and not counted above.

## Proposed cuts (ticket drafts for the coordinator to file)

Each is a draft for `docket new` in the main checkout. Savings are from this data; the owner's decisions are not changed by any of them.

1. **Notify the owner when a PR is posted, with a pending-approval digest.** Touches: the PR-posted step in `skills/dispatch/closeout.md` step 6 and whatever sends the owner its Approve prompt. Expected saving: up to 223 min (13% of the 1,672 min wall), if the eight 05:58–06:15 approvals had arrived at the PR-posted time. Realistic saving is smaller, since the owner also has to act. Check: the next batch's PR → Approve median.
2. **Run the gates before the report, not after Reviewed.** Touches: where the coordinator runs gates in the review step (`closeout.md` steps 1–6); not verified which script runs each gate. Expected saving: the gate part of the 101 min review window (6%); exact gate share needs the gate timestamps from the six builds, which the script does not split out. Check: `gates.json` shows no entries after Reviewed.
3. **Stop publish from re-running gates on an unchanged head after a failure.** Touches: `closeout.py publish`. Expected saving: the publish tail (20 min total; 17.8 min in sk-sij). Check: publish → PR posted median and max for the next cohort.
4. **Start review on the report message, not on a manual Reviewed step.** Touches: the coordinator's review entry in `closeout.md`. Expected saving: 0.4 min median per build (about 1%). Low value; drop unless the next cohort shows a longer report-to-review median.
5. **Publish rebases or retries on a moved base instead of failing after its gates.** Touches: the push step of `closeout.py publish`. Evidence: sk-sij's push failed on a moved base after its gates passed, and the retry reran the gates (both publish logs show `gates … ok`); publish → PR posted was 17.8 min. sk-i4k.2's retry reached its PR in 14 s (stage log 07:33:50 → 07:34:04). Expected saving: up to 17.8 min on sk-sij (about 1% of the 1,672 min wall), 0 min on sk-i4k.2. Check: base-moved failures in the next cohort's publish logs and the coordinator transcript.

Question → answer time is now measured (see Owner question → answer), so it is no longer a gap.

## Limits

- **Guard refusals (resolved).** A Python read of `questions/*.md` was refused with `BLOCKED: Owner action or unclear target: ask the owner through a docket question.` This round used `docket question ls --json`, the read the brief allowed, instead. A heredoc write of `.pi/scratch/base_moved.py` was refused (`could not tell where this script writes`); the file was written with the file tool. Neither refusal changed any data.
- **Report mtime.** For four builds (sk-i4k.1, sk-i4k.2, sk-sij, sk-xr6.5) the report.md mtime is more than a minute after the Reviewed stamp, so the file was rewritten later. The script drops report → review start for any build where mtime is after Reviewed.
- **Republish count not in build records.** Stage transitions do not record republishes. The count comes from the coordinator transcript (see Base-moved republishes).
- **Sample.** All 43 stage-logged builds are from 12-19 only. Owner medians rest on 26 approvals, 8 of which fall in one batch.
- **Build time.** The 72% build share is agent work plus whatever the build runs itself. It is not split here (gate time belongs to sibling sk-f6d).

## Method

Command (portable, reads `~/dev/utils`, writes nothing):

```sh
python3 wait_split.py
```

The script:

```python
"""Split factory-build wall time into build, coordinator and owner waits.
Reads stage logs, Reviewed stamps, report/gates/gate-fail files from the
skills and docket builds/ records (read only). Prints every number in the note.
Usage: python3 wait_split.py
"""
import json, glob, os, re, statistics as st
from datetime import datetime, timezone

def P(s):
    s = s.strip().replace('Z', '+00:00')
    m = re.match(r'(.*\.\d{6})\d*(.*)', s)
    return datetime.fromisoformat((m.group(1) + m.group(2)) if m else s).timestamp()

def T(x):
    return datetime.fromtimestamp(x, timezone.utc).strftime('%m-%d %H:%M') if x else '-'

SKIP = {'sk-myi'}  # this build
builds = []
for lp in sorted(glob.glob(os.path.expanduser('~/dev/utils/skills/builds/*/loop.md'))
                 + glob.glob(os.path.expanduser('~/dev/utils/docket/builds/*/loop.md'))):
    d = os.path.dirname(lp); tid = os.path.basename(d)
    if tid in SKIP: continue
    stg = {}; reviewed = []
    for ln in open(lp).read().splitlines():
        if ln.startswith('- Stage log:'):
            j = json.loads(ln.split(':', 1)[1])
            stg.setdefault((j['from'], j['to']), []).append(P(j['at']))
        elif ln.startswith('- Reviewed:'):
            reviewed.append(P(ln.rsplit(' at ', 1)[1]))
    if not stg.get(('start', 'select')): continue  # not a stage-logged build
    g = lambda a, b: (stg.get((a, b)) or [None])[0]
    gj = os.path.join(d, 'gates.json'); gates = []
    if os.path.exists(gj):
        try: gates = [P(x['time']) for x in json.load(open(gj)).get('gates', [])]
        except Exception: pass
    rep = os.path.join(d, 'report.md')
    builds.append(dict(id=tid, select=g('start', 'select'), build=g('prepare', 'build') or g('prepare', 'design'),
        acc=reviewed[-1] if reviewed else None, report=os.path.getmtime(rep) if os.path.exists(rep) else None,
        publish=g('review', 'publish'), pr=g('publish', 'merge-approval'), approved=g('merge-approval', 'integrate'),
        merged=g('integrate', 'close-out'), end=g('close-out', 'end'), gates=gates,
        gate_fail=len(glob.glob(d + '/gate-fail-*.log'))))

def iv(a, z):
    return (z - a) / 60 if a and z and z >= a else None

def line(name, vals):
    v = sorted(x for x in vals if x is not None)
    if not v: return print(f'{name:52} n=0')
    q = st.quantiles(v, n=4, method='inclusive') if len(v) > 1 else [v[0]] * 3
    print(f'{name:52} n={len(v):2d} median={st.median(v):5.1f}m IQR={q[0]:.1f}-{q[2]:.1f}m range={v[0]:.1f}-{v[-1]:.1f}m')

print('stage-logged builds (excl. sk-myi):', len(builds),
      '| start dates:', sorted({datetime.fromtimestamp(r['select'], timezone.utc).strftime('%Y-%m-%d') for r in builds}))
print('with Reviewed:', sum(1 for r in builds if r['acc']), '| with PR posted:', sum(1 for r in builds if r['pr']),
      '| approved:', sum(1 for r in builds if r['approved']), '| merged (end):', sum(1 for r in builds if r['end']))
print('\n## Phase medians (minutes)')
line('build: build stage -> Reviewed', [iv(r['build'], r['acc']) for r in builds])
line('report -> review start: report mtime -> Reviewed', [iv(r['report'], r['acc']) if r['report'] and r['acc'] and r['report'] <= r['acc'] else None for r in builds])
line('review: Reviewed -> publish stage', [iv(r['acc'], r['publish']) for r in builds])
line('publish -> PR posted (publish -> merge-approval)', [iv(r['publish'], r['pr']) for r in builds])
line('owner: PR posted -> Approve (merge-approval -> integrate)', [iv(r['pr'], r['approved']) for r in builds])
line('merge: Approve -> merge (integrate -> close-out)', [iv(r['approved'], r['merged']) for r in builds])
print('open at PR (no Approve yet):', [r['id'] for r in builds if r['pr'] and not r['approved']])
print('no Reviewed stamp:', [r['id'] for r in builds if not r['acc']])

done = [r for r in builds if r['end'] and r['acc']]
tot = sum(r['end'] - r['select'] for r in done)
seg = dict(build=sum(r['acc'] - r['build'] for r in done), review=sum(r['publish'] - r['acc'] for r in done),
           publish=sum(r['pr'] - r['publish'] for r in done), owner=sum(r['approved'] - r['pr'] for r in done),
           merge=sum(r['end'] - r['approved'] for r in done))
print(f'\n## Wall share, {len(done)} merged builds with Reviewed, total {tot/60:.0f} min (select -> end)')
for k, v in seg.items(): print(f'  {k:8} {v/60:7.0f} min  {100*v/tot:5.1f}%')

print('\n## Gates between Reviewed and publish (coordinator review window)')
in_window = [r for r in builds if r['acc'] and r['publish'] and any(r['acc'] < x <= r['publish'] + 60 for x in r['gates'])]
print('builds with a gates.json entry in the Reviewed->publish window:', len(in_window), [r['id'] for r in in_window])
print('window minutes for those builds (median):', round(st.median([iv(r['acc'], r['publish']) for r in in_window]), 1) if in_window else '-')
print('gates.json entries before Reviewed (all builds):', sum(1 for r in builds if r['acc'] for x in r['gates'] if x < r['acc']))

print('\n## Tails')
for r in sorted([r for r in builds if r['acc'] and r['publish']], key=lambda r: -(r['publish'] - r['acc']))[:4]:
    print(f"  review  {r['id']:10} {iv(r['acc'], r['publish']):5.1f}m  {T(r['acc'])} -> {T(r['publish'])}  gate-fail logs {r['gate_fail']}")
for r in sorted([r for r in builds if r['publish'] and r['pr']], key=lambda r: -(r['pr'] - r['publish']))[:3]:
    print(f"  publish {r['id']:10} {iv(r['publish'], r['pr']):5.1f}m  gate-fail logs {r['gate_fail']}")
print('\n## PR -> Approve by build (minutes), in approval order')
for r in sorted([r for r in builds if r['pr'] and r['approved']], key=lambda r: r['approved']):
    print(f"  {r['id']:12} PR {T(r['pr'])}  Approve {T(r['approved'])}  {iv(r['pr'], r['approved']):5.1f}m")
batch = [r for r in builds if r['approved'] and datetime.fromtimestamp(r['approved'], timezone.utc).strftime('%m-%d %H:%M') >= '12-19 05:58' and datetime.fromtimestamp(r['approved'], timezone.utc).strftime('%m-%d %H:%M') <= '12-19 06:15']
print('approvals in the 05:58-06:15 batch:', len(batch), 'waits (m):', sorted(round(iv(r['pr'], r['approved']), 1) for r in batch))
print('total PR->Approve minutes in that batch:', round(sum(iv(r['pr'], r['approved']) for r in batch)))
print('\ngate-fail logs (all stage-logged builds):', sum(r['gate_fail'] for r in builds), '| builds with >=1:', sum(1 for r in builds if r['gate_fail']))
```

Output (abridged to the numbers cited above; full output is what the script prints):

```text
stage-logged builds (excl. sk-myi): 43 | start dates: ['2026-12-19']
with Reviewed: 30 | with PR posted: 32 | approved: 26 | merged (end): 25
build: build stage -> Reviewed                       n=30 median= 58.8m IQR=40.0-65.0m range=16.4-157.1m
report -> review start: report mtime -> Reviewed     n=26 median=  0.4m IQR=0.3-0.6m range=0.2-8.8m
review: Reviewed -> publish stage                    n=30 median=  0.0m IQR=0.0-0.0m range=0.0-38.5m
publish -> PR posted (publish -> merge-approval)     n=32 median=  0.1m IQR=0.1-0.1m range=0.1-17.8m
owner: PR posted -> Approve (merge-approval -> integrate) n=26 median=  3.8m IQR=1.3-22.8m range=0.5-52.1m
merge: Approve -> merge (integrate -> close-out)     n=26 median=  0.1m IQR=0.0-0.3m range=0.0-0.7m
## Wall share, 23 merged builds with Reviewed, total 1672 min
  build       1210 min   72.4%
  review        101 min    6.0%
  publish        20 min    1.2%
  owner         276 min   16.5%
  merge          5 min    0.3%
builds with a gates.json entry in the Reviewed->publish window: 6
window minutes for those builds (median): 17.8
gates.json entries before Reviewed (all builds): 47
approvals in the 05:58-06:15 batch: 8 waits (m): [1.2, 10.6, 11.0, 23.8, 25.9, 47.1, 51.2, 52.1]
gate-fail logs (all stage-logged builds): 27 | builds with >=1: 12
```

Commands used for the other checks (read only):

- `docket doc path note research sk-myi-wait-split` (confirmed the research note path convention; the note lives in this worktree because the brief scopes writes to it).
- `grep -l "base moved" <coordinator-scratchpad>/*publish*.log` (4 files, 3 tickets; see Base-moved republishes).
- `grep -o 'failed at push [^:]*: base moved' <coordinator-transcript>.jsonl | sort | uniq -c` (raw matches; each event appears twice in the transcript).
- `docket question ls --json` from `~/dev/utils/skills` and `~/dev/utils/docket`, saved as `q-skills.json` and `q-docket.json`, then `python3 q_split.py q-skills.json q-docket.json` (`READ_AT=$(date +%s)` sets the read time for open-question ages).
- `python3 base_moved.py <coordinator-transcript>.jsonl`.

### q_split.py

```python
"""Question -> answer times for the 2026-12-19 factory cohort.
Inputs: `docket question ls --json` output saved from ~/dev/utils/skills and ~/dev/utils/docket,
plus the stage-logged builds/*/loop.md records (for ticket ids and build terminals).
Usage: python3 q_split.py /tmp/sk-myi/q-skills.json /tmp/sk-myi/q-docket.json
"""
import glob, json, os, re, statistics as st, sys
from datetime import datetime, timezone

def P(s):
    s = s.replace('Z', '+00:00')
    m = re.match(r'(.*\.\d{6})\d*(.*)', s)
    return datetime.fromisoformat((m.group(1) + m.group(2)) if m else s).timestamp()

# cohort: stage-logged builds, excluding sk-myi (same population as wait_split.py)
cohort, terminals = {}, set()
for lp in sorted(glob.glob(os.path.expanduser('~/dev/utils/skills/builds/*/loop.md'))
                 + glob.glob(os.path.expanduser('~/dev/utils/docket/builds/*/loop.md'))):
    tid = os.path.basename(os.path.dirname(lp))
    lines = open(lp).read().splitlines()
    if tid == 'sk-myi' or not any(l.startswith('- Stage log:') for l in lines): continue
    cohort[tid] = lines
    for l in lines:
        if l.startswith('- Terminal:'): terminals.add(l.split(':', 1)[1].strip())

qs = []
for f in sys.argv[1:]:
    for q in json.load(open(f)):
        qs.append(q)
seen = {}
for q in qs: seen[q['id']] = q          # same question can appear in both repos
qs = list(seen.values())

def minutes(q):
    if q.get('status') != 'answered' or not q.get('answered') or not q.get('created'): return None
    return (P(q['answered']) - P(q['created'])) / 60

def who(q):
    a = q.get('asked_by')
    if not a: return 'no asker'
    addr = a.get('address')
    if addr in terminals: return 'build terminal'
    return f"named terminal {a.get('name') or '-'}"

def line(name, vals):
    v = sorted(x for x in vals if x is not None)
    if not v: return print(f'{name:60} n=0')
    q = st.quantiles(v, n=4, method='inclusive') if len(v) > 1 else [v[0]] * 3
    print(f'{name:60} n={len(v):3d} median={st.median(v):7.1f}m IQR={q[0]:.1f}-{q[2]:.1f}m range={v[0]:.1f}-{v[-1]:.1f}m')

day = lambda q: (q.get('created') or '')[:10]
print('questions loaded (deduped by id):', len(qs), '| statuses:', {s: sum(1 for q in qs if q.get('status') == s) for s in ('answered', 'withdrawn', 'open')})
print('build terminals in cohort records:', len(terminals))

coh = [q for q in qs if q.get('ticket') in cohort]
print('\n## A. Questions joined to a cohort ticket (any date)')
print('joined questions:', len(coh), '| tickets with >=1 question:', len({q['ticket'] for q in coh}))
line('all joined, answered', [minutes(q) for q in coh])
for label in ('build terminal', 'named terminal', 'no asker'):
    line(f'  asker = {label}', [minutes(q) for q in coh if who(q).startswith(label)])
for k in ('confirm', 'choice', 'design', 'text'):
    line(f'  kind = {k}', [minutes(q) for q in coh if q.get('kind') == k])

print('\n## B. Questions created on 2026-12-19 (cohort window), any ticket')
d19 = [q for q in qs if day(q) == '2026-12-19']
print('created 2026-12-19:', len(d19), '| joined to cohort ticket:', sum(1 for q in d19 if q.get('ticket') in cohort))
line('created 2026-12-19, answered', [minutes(q) for q in d19])
line('created 2026-12-19, joined to cohort', [minutes(q) for q in d19 if q.get('ticket') in cohort])

print('\n## C. Build-to-coordinator (asker = build terminal), joined to cohort')
bq = [q for q in coh if who(q) == 'build terminal']
line('build-asked, answered', [minutes(q) for q in bq])
print('  open or withdrawn among joined:', sum(1 for q in coh if q.get('status') != 'answered'))

print('\n## D. Joined question list (2026-12-19 created)')
for q in sorted([q for q in coh if day(q) == '2026-12-19'], key=lambda q: q['created']):
    m = minutes(q)
    print(f"  {q['ticket']:11} {q['kind']:8} {who(q):24} created {q['created'][11:16]}Z answered {'-' if m is None else f'{m:6.1f}m'} status {q['status']}")

print('\n## E. Open joined questions, age at read time')
import time
read_at = float(os.environ.get('READ_AT', time.time()))
print('read at (UTC epoch, from READ_AT or now):', round(read_at))
for q in [q for q in coh if q.get('status') == 'open']:
    print(f"  {q['ticket']:11} created {q['created'][:16]}Z age {(read_at - P(q['created'])) / 60:.0f}m")
print('joined questions by created day:', {d: sum(1 for q in coh if day(q) == d) for d in sorted({day(q) for q in coh})})
print('joined questions with asker not coordinator-named:', sum(1 for q in coh if not who(q).startswith('named')))
print('asker names on joined questions:', sorted({(q.get('asked_by') or {}).get('name') or '-' for q in coh}))
```

### base_moved.py

```python
"""Count 'base moved' publish failures in the coordinator transcript (tool results).
Each failure is a tool result whose stdout contains 'failed at push <branch>: base moved'.
Deduped by (timestamp, branch) since the same result is stored twice.
Usage: python3 base_moved.py <coordinator transcript.jsonl>
"""
import json, re, sys
from collections import Counter

seen = {}
pat = re.compile(r'failed at push (\S+?): base moved')
for line in open(sys.argv[1]):
    if 'base moved' not in line:
        continue
    try:
        o = json.loads(line)
    except Exception:
        continue
    ts = o.get('timestamp', '')
    blob = json.dumps(o).replace('\\n', '\n')
    for m in pat.finditer(blob):
        seen[(ts, m.group(1))] = True

print('distinct base-moved push failures (timestamp, branch):', len(seen))
by_day = Counter(ts[:10] for ts, _ in seen)
print('by UTC day:', dict(sorted(by_day.items())))
rows = sorted(k for k in seen if k[0][:10] == '2026-12-19')
print('2026-12-19 events:')
for ts, br in rows:
    print(f'  {ts}  {br}')
print('2026-12-19 by branch:', dict(Counter(br for _, br in rows)))
```
