# Design pack: merge rules follow project type

Spec: docs/specs/merge-types.md · Drawn at: docket 8b9a5d5c (main checkout; `docket-cli/src/pull.rs`, `docket-core/src/config.rs`), dotfiles `agents/claude-hooks/merge-approval.py`, skills `factory/factory.yaml` · Legend: green = added, amber = changed, red = removed

## Data

No database. The records involved are owner settings and repo files; changes marked.

```mermaid
erDiagram
    PROJECT_SETTINGS ||--o| MERGE_TYPE : "has type"
    MERGE_TYPE ||--|{ TYPE_RULE : "defined by"
    PULL_REQUEST }o--|| PROJECT_SETTINGS : "belongs to"
    PULL_REQUEST ||--o| LOOP_RECORD : "built by"
    PROJECT_SETTINGS {
        string key
        string path
        string prefix
        string github
        string type "+ type (default production)"
        list protected_paths "+ protected paths"
    }
    TYPE_RULE {
        string name "+ in factory.yaml x-house.merge-types"
        bool owner_approve "+"
        bool review "+"
        string gate "+ full or builds-and-tests"
    }
    LOOP_RECORD {
        list stage_log "~ moves carry head SHA"
    }
    PULL_REQUEST {
        string head
        string body "Merge Danger door read"
        list changed_files "~ read for every typed project"
    }
```

| Change | What it does | Reversible | Backfill |
| --- | --- | --- | --- |
| project settings: `type`, `protected_paths` | owner-only, per machine; missing type = production | yes (delete keys) | starting types per spec decision 7, written by the owner's settings step |
| factory.yaml `x-house.merge-types` | type table, protected path in skills | yes (revert pull request) | three types |
| stage log head SHA | review and publish moves record the head they were made at | yes | none: older builds have no typed verdict, so they stay owner-approved |

## State

Skipped: the spec has no state table and names no state event. The verdict is a pure decision table (spec, "Verdict table"); the pull request's own life (open, merged) is unchanged.

## Flows

### Personal project: merge without Approve

```mermaid
sequenceDiagram
    participant C as Coordinator
    participant L as Loop record
    participant D as docket pull show
    participant S as Owner settings
    participant F as factory.yaml (skills main)
    participant H as Merge hook
    participant G as GitHub
    participant I as Inbox
    C->>L: stage log build→review, review→publish at head H1
    C->>G: open pull request (body with Merge Danger)
    C->>H: gh pr merge N --match-head-commit H1
    H->>D: docket pull show URL --json
    D->>S: + project type = personal, protected paths
    D->>F: + rule for personal (cached)
    D->>G: head, body, changed files
    D->>L: + gate and review at H1?
    D-->>H: + approved true, reason type_personal
    H-->>C: allowed
    C->>G: merge pinned to H1
    C->>I: + "Merged by the personal rule" notice
```

### Refused: protected path or one-way door on a personal project

```mermaid
sequenceDiagram
    participant C as Coordinator
    participant H as Merge hook
    participant D as docket pull show
    participant O as Owner
    C->>H: gh pr merge N --match-head-commit H1
    H->>D: docket pull show URL --json
    D-->>H: approved false (changes .factory/ or door one-way)
    H-->>C: refused: wait for owner Approve
    O->>D: Approve on Pull requests screen at H1
    C->>H: retry
    D-->>H: approved true, owner_approved
```

### Production: unchanged

```mermaid
sequenceDiagram
    participant C as Coordinator
    participant H as Merge hook
    participant D as docket pull show
    C->>H: gh pr merge N --match-head-commit H1
    H->>D: docket pull show URL --json
    D-->>H: approved only with owner Approve at H1 (as today)
```

## UI

Skipped: the spec changes no page. The Inbox notice uses the existing message view; showing the type on the Pull requests screen is a separate design ticket (spec decision 13).
