# Features

ID: `F-<id>-<slug>`, where `<id>` is the creation minute (UTC) in base 36: `node -e 'console.log(Math.floor(Date.now()/60000).toString(36))'`. Commits and PRs cite only `F-<id>`.

<!-- Insert each row ordered by ID (creation time), not appended at a fixed bottom — keeps the index merge-safe across parallel worktrees. -->

| ID | Title | Status | Owner | Depends on | Impacted areas | Docs |
|---|---|---|---|---|---|---|
| F-ho5o0-base-bandeja | Example feature | draft | TBD | - | `src/example/**` | [brief](features/F-ho5o0-base-bandeja.md), [plan](plans/F-ho5o0-base-bandeja-plan.md) |
| F-ho6s0-tela-bandeja | Example feature | draft | TBD | - | `src/example/**` | [brief](features/F-ho6s0-tela-bandeja.md), [plan](plans/F-ho6s0-tela-bandeja-plan.md) |

## Status Values

- `draft`
- `blocked`
- `planned`
- `approved`
- `in_progress`
- `done`
- `deprecated`
