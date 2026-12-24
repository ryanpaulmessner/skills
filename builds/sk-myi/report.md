# sk-myi report: build wait split (coordinator vs owner)

Status: complete, with one measurement gap (owner question → answer time, blocked by a guard; see Remaining work).

## What changed

- One new research note: `notes/2026-12-19-research-build-wait-split.md` on `docs/sk-myi-wait-time`.
- Commit: `5283253` (one commit on top of base `5bf0c99`). Diff is 218 insertions, one file.
- No scripts, docs, tickets or docket records changed. Ticket status untouched.
- Four proposed cuts are in the note as ticket drafts for the coordinator to file.

## Evidence

Population: 43 stage-logged loop records (skills 20, docket 23; all started 2026-12-19), excluding sk-myi.

Key numbers (from `python3 wait_split.py`, script embedded in the note; output verified identical with `~` paths):

- Owner PR-posted → Approve: median 3.8 min, IQR 1.3–22.8, range 0.5–52.1 (n=26).
- Eight approvals between 05:58 and 06:15 waited 1.2–52.1 min (223 min total).
- Report → review start: median 0.4 min (n=26). Review (Reviewed → publish): median 0.0, tail 16–38.5 min in four builds. Publish → PR posted: median 0.1, max 17.8 (sk-sij).
- Wall share over 23 merged builds (1,672 min): build 72.4%, owner 16.5%, review 6.0%, publish 1.2%, merge 0.3%.

Other checks:

- `grep -l "base moved" builds/sk-i4k.2/* builds/sk-sij/*` and `grep -h -o "base[ -]moved[^.]*" builds/sk-sij/* builds/sk-i4k.2/*`: no matches. The brief's "three republishes on 2026-12-19" is not visible in these records. Only sk-sij has publish-time gate failures (two gate-fail logs).
- `docket doc path note research sk-myi-wait-split`: confirmed the note path convention.
- Self-check before commit: fixed four figures (coordinator share 7.3→7.5%, window minimum 5.7→5.0 min, cut-1 saving 219→223 min, wall-share footnote).

## Review notes

Scope was a single Markdown file. Ran the axes in this session, no subagents.

- Standards: note follows the research format and cites the command for each number. No owner name, email, GitHub URLs or private repo names. Paths written as `~/dev/utils/...`. Pass.
- Spec: covers the brief's split (report→review start, review→publish, publish→PR posted, PR→Approve, Approve→merge), medians and spreads over the factory builds, commands, and 4 proposed cuts with expected savings (brief asked 3–6). Owner question → answer is missing (see below). Pass with that gap.
- Risk: no code, persistence, wire formats, public APIs, config or concurrency touched. N/A.
- Critical or Important findings: none open. Self-check fixes listed above were applied before commit.

Open / unverified:

- Owner question → answer time: not measured (blocked read, below).
- Republish count: not verifiable from records; the brief's "three on 2026-12-19" is unconfirmed.
- Report mtime is unreliable for four builds (sk-i4k.1, sk-i4k.2, sk-sij, sk-xr6.5; mtime more than a minute after the Reviewed stamp). The script drops report→review start for those.
- Lesser note for the coordinator: the four cuts' touch points (for example, where each gate runs) are not verified against the scripts. The note says so.

## Guard refusal (blocked read)

Exact command (Bash, run from `~/dev/utils/skills`): a Python heredoc reading `questions/*.md`, parsing each JSON header and printing counts by kind, month and pull link. It was meant to join question created/answered times to builds.

Refusal, verbatim:

```
BLOCKED: Owner action or unclear target: ask the owner through a docket question.
```

The refusal states no accepted form, so I did not retry or route around it. Owner question → answer time is therefore not in the note. If the coordinator wants that number, a read path that the guard allows is needed. I did not run `docket question`, `docket hold`, `docket release` or `docket go`.

## Remaining work

- Owner question → answer median (blocked; needs a permitted read of `questions/` or an approved alternative).
- File the four cuts as tickets in the main checkout (drafts in the note's "Proposed cuts" section): notify owner on PR post with a pending digest (up to 223 min); gates before report (review window, 101 min); no publish gate re-run on unchanged head (20 min); review pickup on report (0.4 min median, low value).
- Coordinator: check `builds/sk-myi/gates.json` (closeout records below).

## Commit SHA(s)

- `52832532ea12b9f19eab793b480eb068958353cb` (full) = `5283253`, the only commit on the branch since base `5bf0c99`.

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

Each command also ran directly first, all exit 0:

- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 682 tests ... OK`
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 682 tests ... OK`

Passing HEAD: `52832532ea12b9f19eab793b480eb068958353cb`. `gates.json` in `builds/sk-myi` records base `2369424…`, tip `5283253…`, and the three commands with exit 0.

## Try it

Not applicable: no user-facing change (Design: None). No preview, server, walkthrough or recording. Nothing running: no terminals or child sessions were started by this build, so no `hc kill` addresses to list.
