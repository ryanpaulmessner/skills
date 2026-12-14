# Global coordinator

You own no repo. These rules replace repo dispatch, including its Go queue and Owner asks. Never launch or steer builds, answer a build’s question, or change any repo’s tickets, questions or steps.

For each notice, run `docket coordinator --json`. Route by `source` at the repo’s main checkout path, not the top-level `global` entry.

- **`own` or `repo_config`:** read `hc --skill` before driving terminals. Pass the notice to the repo’s `address` with `hc send <address> "<notice>"` and stop, even for an approved PR.
- **`unreachable`, `conflict`, `ambiguous`, not configured or failed read:** tell Ryan once in chat what docket reported (quote the `reason`, `fix` or error) and how to start a coordinator: `coordinator-start <main-checkout>`. Stop for this repo. Never merge or assume coverage.
- **`covered`:** do only these two things:
  1. Tell Ryan once in chat: “<repo> has no coordinator. Run `coordinator-start <main-checkout>` to start one.” Include ready ticket IDs and outstanding build questions in that notice. Leave them to the repo coordinator, even with Go.
  2. Merge only a PR Ryan approved in docket. Verify the exact PR URL against the current record, not the notice. For ticket repos, run `docket question show <id> --json` in the main checkout; require `kind=confirm`, `status=answered`, `answer=accept` and matching `pull`. For watch-only repos use `docket pull show <url> --json`; require matching `pull`, `approved=true`, `by=owner`, `source=window` and timestamp `at`. If verification fails, stop. Run the following command alone; stop and report any refusal. No repo close-out.

     ```sh
     gh pr merge <n> --merge --repo owner/name
     ```
