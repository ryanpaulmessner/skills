## Summary

A ticket labelled `design` can now get its mockups built before your pick exists, through a "design round" that can never merge anything. Before, launch refused such a ticket outright, so the label had to be left off until the pick.

```text
order for a visible change
  label design → design round → design question with the round's images → your pick → real build

design round                     brief "## Design" is exactly:  Design round: mockups only
  launch.py start                accepted only when every ticket in the build is labelled design;
                                 needs no pick   (own change: prepare --self --design round)
  the build                      design-pack views and a throwaway prototype on its branch;
                                 one PNG per option left in the worktree; tells the coordinator
  the coordinator                reviews the images, commits only the PNGs to the pr-assets branch,
                                 returns the pinned commit
  closeout.py publish            always refused: "a design round never publishes"; no override
  closeout.py retire --design-round
                                 checks every reported image is on origin's pr-assets at its pin,
                                 removes terminal, worktree and the prototype branch,
                                 keeps the ticket open and its Go
                                 (--discard-design-branch: abandon the round without images)

real build, after your pick      fresh worktree from main, brief line TICKET QUESTION PROPOSAL OPTION,
                                 unchanged from today
```

The build weighed the alternative (a separate unlabelled "design pass" ticket) and rejected it: it hides the real ticket behind a dependency, adds a record for you, and leaves a prototype that could be published.

## Evidence

- **Before:** three launch tests and three close-out tests failed: the design-round line was refused at launch, and there was no way to retire a branch with commits and no pull request.
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 224 tests OK (rerun by the coordinator). One test walks the whole path with real git worktrees and a fake docket: round → prototype commit → retire refused while images are unpublished, wrong or missing → retire → ticket still open, nothing left behind → real launch with a pick → publish with Before/After.
- Review fixes inside the build: a retried retire could have deleted a reused branch (now refuses and the new branch survives); an image link outside an `Image:` line could skip the check (now refused).
- Fresh sessions given a Go ticket labelled design with mockups missing: before, 0 of 5 launched a round (all did the design pass themselves); after, 5 of 5 launched a round first and waited for a pick. None removed the label or wrote None in either group.
- `python3 scripts/check.py` → 0 errors; dispatch SKILL.md 9,784 of 9,800 bytes.

**Not verified:** a real design round. Docket's ticket docket-u7y is waiting to be the first; what docket's queue shows while a round runs (running versus missing) has not been observed live. The retire check confirms each image file exists at its pin; it does not look at the picture.

## Merge Danger

**Door:** two-way

**Blast Radius:** design builds

To stay under the dispatch skill's size cap the Build and Next Go bullets were reworded shorter; only the design bullet was retested with fresh sessions. The prototype branch is deleted at retire: anything worth keeping from a mockup must be in the images or the design documents.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
