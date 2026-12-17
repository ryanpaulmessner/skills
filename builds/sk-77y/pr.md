## Summary

A change to what a user sees can no longer reach a build without the owner's recorded answer on design images, or reach a pull request without screenshots. The launcher and close-out refuse; the planning skills route such work through the design pack first.

```text
"what a user sees" = a window, page, terminal layout, theme, colour or interface copy

planning (tight-spec, to-tickets; flow and implement point here)
  ticket changes what a user sees
    → not buildable until the owner has seen the design-pack UI views as images
      and accepted or picked one in a docket question listing those images
    → the ticket records that question id

brief (brief-template.md), new required section
  ## Design
  None: nothing a user sees changes.
     or
  Approved: <question id>
  <image paths or URLs the owner saw>

launch.py start
  Design missing or malformed                          → refused
  Approved: question not for this ticket or its epic   → refused
            unanswered, or declined                     → refused
            no image / design-pack file in evidence     → refused
  launch.py prepare --self now needs --design none | <question id>

a build that finds it must change what a user sees beyond its Design section
  → stops and asks the coordinator; does not build it

closeout.py publish
  Approved design and no embedded image under "## Evidence"   → refused
  (an image mentioned only under "Not verified" does not count)
  build prepared before this change (no Design line)          → warning only

pr skill
  a visual change, including one beyond the title (a colour sweep, a restyle),
  goes in the title and the Summary with before/after captures;
  a missing capture stops publication instead of going under "Not verified"
```

Docket will gate on the same approval later (docket-86l). The lookup is one function, `check_approval` in `launch.py`, so its record can be swapped in.

## Try it

After merge, from the main checkout:

```sh
python3 skills/dispatch/scripts/launch.py prepare sk-77y --name try-design --branch chore/sk-77y-try --self
```

Expect a refusal: `Design: --self requires --design none or --design <question id>; the owner must answer on the design images first`. Nothing is created.

## Evidence

- **Before:** a brief with no design record launched; a pull request body with no captures published. New tests failed first (12 launch failures, 6 publish failures).
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → OK on the branch merged with main (rerun by the coordinator; 208 before the merge). Covers every refusal above, the `None` and valid `Approved` paths, `prepare --self`, and the legacy warning.
- Fresh planning sessions asked to make "restyle the settings window" buildable: none briefed a build early before or after; what changed is recording your decision on images. Before, 0 of 5 required a docket question with image evidence; after, 5 of 5 did.
- Fresh pull request sessions for a colour sweep beyond the title, with captures available: before, 4 of 5 named it in title and Summary with embedded captures; after, 5 of 5.
- A brief generated in a scratch repo shows the Design slot and the new stop rule.
- `python3 scripts/check.py` → 68 skills, 0 errors; always-on token total unchanged.

**Not verified:** the ticket's end-to-end acceptance. No real user-visible change has yet gone through the whole path with you answering on images and the pull request showing them. The script checks that an image is embedded, not what it shows; whether the title and Summary name the change is still a reviewer's check.

## Merge Danger

**Door:** two-way

**Blast Radius:** every build

From this merge on, every new brief must fill the Design section and every coordinator's own change must pass `--design`; a missing one is refused at launch. "Interface copy" counts as visible, so even a one-word label change needs your answer on an image first. Builds already in flight publish with a warning.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
