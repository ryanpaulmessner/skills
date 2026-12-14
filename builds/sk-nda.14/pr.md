## Summary

Two commands replace hand work in the coordinator's loop: a check of the owner's approval before a merge, and filling a brief from one file.

```text
closeout.py approved <ticket> [--approved-in-chat]
  find the build branch's pull request
  already merged                                  -> "already merged <url>", exit 0
  answered accept whose pull URL equals it        -> "approved <url>" + "gh pr merge <n> --merge", exit 0
  no pull request | no answer | declined | wrong URL -> exit 2 naming what is missing
  shares retire's approval check; never merges (the guard wants the merge typed as one plain command)

launch.py fill <ticket> --from <file>
  file: one "## <blank name>" section per blank in the prepared brief
  every blank supplied, no unknown section -> brief rewritten in one step, same lock as start
  otherwise exit 2 listing missing and unknown names; brief byte-identical
```

## Try it

After approving this pull request you can run, from the skills checkout:

```sh
python3 ../skills-approved/skills/dispatch/scripts/closeout.py approved sk-nda.14
```

You should see `approved` with this pull request's URL and the merge command on the next line. The coordinator runs exactly this before merging.

## Evidence

- **Before:** about fifteen merges on 2026-12-13/14 were preceded by reading the answer and comparing the pull request URL by eye; each brief took seven separate edits once the guard stopped accepting an inline script.
  **After:** tests in scratch repos with loop records written by `launch.py` and the real `docket` for document paths, each failing first: exact output for approved, no pull request, unanswered, declined, wrong URL, already merged, chat-only approval outside docket's config; fill with all sections, missing and unknown sections refused with the brief byte-identical, then `start` passing its blank check.
- Review found and fixed: an old merged pull request for the same branch name masked an open one; a brief with private permissions became world-readable after fill.
- 129 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch.

- Live, right after this pull request was opened and before any approval: `closeout.py approved sk-nda.14` exited 2 with `no answer for this PR … need an answered accept for https://github.com/rpmessner/skills/pull/53`. This line was added by rerunning `closeout.py publish` with a changed body, which is the first real use of the body-update path (sk-nda.9).

**Not verified:** the approved path on a real merge (it runs when this one is approved) and `fill` on a real brief; both tickets stay open until the coordinator has done each once.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Two added subcommands; `retire`'s approval check now goes through the shared function.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
