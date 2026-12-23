# Workflow Presets

Presets select the smallest delivery process that preserves the required evidence. They are not new skills and do not add another command surface.

Select one explicitly with `@feature-delivery <preset> <goal>`, or let triage select it from the conditions below. Repository `AGENTS.md` rules always win.

| Preset | Use when | Record | Execution | Gates |
|---|---|---|---|---|
| `turbo` | Single local, reversible, low-risk correction with clear acceptance | Inline scope and evidence | Direct, no agents | Focused checks and inline review |
| `fast-contract` | Existing verified HTTP/event contract; one consumer module plus adapter/host/tests; no persistence, auth, public contract, migration, shared UI or cross-feature ownership change | Contract Snapshot in task header or existing issue | One Worker, one Validator, focused checks, final build | One user decision only for `decision_required`; retry same task once |
| `standard` | Well-understood feature or scoped refactor with product behavior but no hard-to-reverse architecture decision | Feature brief + plan | Single worker inline or sequential tasks | Plan review, focused checks, final verification |
| `full` | New or changed public contract, persistence, auth, migration, shell/design-system boundary, Figma/new screen, cross-repo dependency, or real parallel ownership | Brief/PRD, ADR when needed, plan with ownership/waves | Coordinator + waves | Contract-first gate, one consolidated plan review, Validators per workstream, frozen-diff final build |

## Routing

1. Preserve existing plans and mandatory project gates. Route known full triggers to `full` first, even when speed is requested. Never infer low risk from line count.
2. Honor an explicitly requested eligible preset. Otherwise choose `fast-contract` for an evidenced integration meeting every condition in `references/contract-execution.md`.
3. Automatically choose `turbo` only for a direct, trivial, single-owner fix with known impact, reversible edits and a concrete check. Examples include a local typo, isolated presentation fix or private rename with verified references. Require evidence for every condition.
4. Outside an eligible fast-contract, exclude integrations, money calculations, financial rules, security, permissions, shared interfaces, infrastructure, dependency or build changes, substantive behavior changes and unclear impact from turbo. Use at least `standard` for these. For example a one-line rounding change needs domain verification and an optional public DTO field needs `full`.
5. Default to `standard`. Record routing evidence, scope and cost preference inline before artifacts. Use economy for speed requests. Promote on new evidence and retain prior decisions. Never restart discovery solely because a user answered a pending question.

## Shared safety floor

Every preset keeps: explicit write scope, current contract/code evidence, focused verification, protected baseline tests, fresh final evidence, and no unapproved external mutation. Presets only remove ceremony that does not add evidence for that risk level.
