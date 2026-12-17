# Publishing ticket files

Use in a main checkout with `tickets/`. Require a configured ticket prefix. Set `TICKETS` in the shell to the executable selected by the `tickets` skill. The CLI writes locally without a server.

`--body` takes text, not a filename. Keep the approved spec as the epic body; child bodies contain
What to build, Interfaces when needed, and Acceptance checkboxes. `--blocked-by` takes comma-separated
ids. Create blockers first. Use direct CLI calls and inspect failures.

In a docket repo every body, the epic's included, starts with the approval parts from the `tickets`
skill (Docket approval parts); docket refuses a body without them. Put the spec or the What to build,
Interfaces and Acceptance text under `## Details` after the parts.

```bash
set -euo pipefail
# Skip new epic when the source is an existing ticket; keep its body unchanged.
EPIC=$("$TICKETS" new "<feature title>" --type epic --body "$(< "$SPEC")" --json | jq -er '.id')

T1=$("$TICKETS" new "<first ticket title>" --parent "$EPIC" --body "$(< "$FIRST_BODY")" --json | jq -er '.id')
T2=$("$TICKETS" new "<next ticket title>" --parent "$EPIC" --blocked-by "$T1" \
  --body "$(< "$NEXT_BODY")" --json | jq -er '.id')

"$TICKETS" check --json | jq -e '.valid == true'
"$TICKETS" tree "$EPIC" --json
"$TICKETS" ready --json | jq --arg epic "$EPIC" '[.[] | select(.parent == $epic)]'
```

`SPEC`, `FIRST_BODY`, and `NEXT_BODY` are paths to the approved prose. The example publishes two
slices; repeat `new` for the approved breakdown. Inspect returned ids, bodies and edges: handled I/O
failures may warn with exit 0, so exit status alone is not proof of publication. Stop on missing JSON
or a refused write; inspect existing files before retrying to avoid duplicate tickets.

Late edge: `$TICKETS dep add <blocked> <blocker>` / `$TICKETS dep rm <blocked> <blocker>`, then
`$TICKETS check`. Do not block a child on its own epic. Hand the files to the coordinator for an
authorized commit; publishing neither commits nor starts implementation.
