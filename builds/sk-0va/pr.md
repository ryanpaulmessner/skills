## Summary

`closeout.py records` works again for a ticket whose earlier records pull request has merged. Before, it refused on the leftover branch and the coordinator had to publish under an unrelated ticket id.

```text
records --ticket T
  chore/T-records does not exist (locally or on origin)        →  use it, as today
  it exists, its pull request from this repo is MERGED into the
    selected base, and every tip of it is in the fetched base  →  try chore/T-records-2, then -3 …
  it exists and anything else is true (open, closed unmerged,
    merged into another base, a fork's pull request, tip not
    in the base)                                               →  refuse, naming the branch
```

Earlier branches are never deleted or reused.

## Evidence

- **Before:** `closeout.py records --ticket sk-2ig` refused with `inspect existing branch chore/sk-2ig-records` although its pull request 91 had merged. Six new tests on scratch git repos failed first, including two that showed the old code reusing a remote-only open branch and a first fix accepting a same-named fork pull request.
  **After:** all 11 records tests pass: repeat publication on the work branch and on main, earlier local and origin tips untouched, refusal when only the remote numbered tip is unmerged.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → OK (rerun at publish) and 267 tests OK under Python 3.9 (build's run); `scripts/check.py` 0 errors.

**Not verified:** a real second records run against GitHub; the next records pull request will be the first.

## Merge Danger

**Door:** two-way

**Blast Radius:** records

🤖 Generated with [Claude Code](https://claude.com/claude-code)
