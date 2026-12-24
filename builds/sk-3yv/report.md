# sk-3yv report: record coordinator takeover with `docket doc takeover`

## What changed

Prose only. No dispatch script changed, so no script tests were added.

- `skills/dispatch/closeout.md`
  - `checks failed` and `conflicts with BASE` (Sent back): if the coordinator fixes it itself, run the takeover first when the build terminal is gone.
  - New **Takeover** paragraph under Close out. It names `docket doc takeover <ticket>`, run once, before the first step, from the coordinator terminal (`HC_TERMINAL_ID`). It covers: a sent-back fix, a publish conflict after the build ended, or a stopped build's close-out. It never applies to a live build, a build terminal, or a `--self` build. It also says to read refusals rather than retry.
- `skills/dispatch/recovery.md`: the "Stopped without a report" paragraph points to the takeover when the coordinator then finishes that close-out.

Commit: `e1c5051` on `docs/sk-3yv-takeover` (base `9bec206`).

Scripts checked: `loop_record.py` and `launch.py` (including `--self`) write no takeover-like field, so `Taken over:` stays docket-only, as decided.

## Evidence

- `docket doc takeover --help` matches the brief's description (live `role=coordinator`, in_progress, loop exists, not already taken over).
- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`, exit 0.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 672 tests, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 672 tests, OK, exit 0.
- Recorded gates at HEAD `e1c50517c18eca12fa14cd977ccd9b77c2822fe6`: `closeout.py gate sk-3yv` returned `gates docs/sk-3yv-takeover: ok`, exit 0. Gate list, in order:
  1. `python3 scripts/check.py`
  2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

## Review notes (code-review: Standards, Spec, Risk)

- Standards: prose follows the surrounding closeout/recovery style. Bold lead-ins, one sentence per rule, and `$D` paths are unchanged. No Critical or Important findings.
- Spec: covers the three takeover points from the brief (sent-back fix, publish conflict after the build ended, stopped build close-out). Scope is limited to the two files the brief allows. No script, docket, house-guard, factory or ticket changes.
- Risk: docs only. No persistence, wire formats, public API, shared config or concurrency is touched. The write is performed by docket, not by these files.

Open (lesser):
- Unverified live: I did not run `docket doc takeover` against a real coordinator terminal or a scratch repo. The brief's "after docket #374 is merged and installed" check is still pending. The `docket doc takeover --help` text is the only evidence for the refusal conditions I wrote into the prose.
- `--self` builds: the brief's "Never for a --self build" line is my reading. Such a build has no separate build terminal, and launch.md says docket-ewl will change how it counts. If the coordinator should take over a `--self` build too, this needs a decision.
- Untracked `.pi/` in the worktree is not mine and is not committed.

## Remaining work

None in this worktree. The coordinator owns publication, ticket status and the post-#374 live check.

## Try it

Not applicable. No user-facing change (Design: None). No preview, walkthrough or recording.

## Terminals

I started no terminals or child sessions. Nothing to `hc kill`.
