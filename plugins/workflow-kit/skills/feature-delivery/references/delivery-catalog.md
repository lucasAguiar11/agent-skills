# Delivery Catalog

## Plugin installation

When installed from the `workflow-kit` plugin (Cursor, Claude Code, or Codex), invoke the orchestrator as:

| Platform | Invocation |
|---|---|
| Cursor | `/feature-delivery` |
| Claude Code | `/workflow-kit:feature-delivery` |
| Codex | `@workflow-kit` or `@feature-delivery` |

Bundled helper skills follow the same plugin namespace in Claude Code, for example `/workflow-kit:review-plan`.

If the host loads plugin skills without namespace, `/feature-delivery` and `$feature-delivery` remain valid aliases.

Repository-specific domain rules still live in the project `AGENTS.md`, not in this skill.

## Related Skills

Use these local/project skills when appropriate:

- `prd`: create a PRD when the idea is broad, stakeholder-facing, or unclear.
- `create-architectural-decision-record`: create an ADR for structural decisions.
- `create-implementation-plan`: create a new plan.
- `update-implementation-plan`: update an existing plan.
- `fast-subagent-protocol`: required before subagent launch; context reuse, role-specific checkpoints, safe cancellation, and centralized verification.
- `safe-handoff-execution`: contract snapshot, write boundaries, and safe editing for cross-repository handoffs.

Use installed/global workflow skills when available:

- `review-plan`: review implementation plans before execution.
- `verification-before-completion`: verify before claiming completion.
- `simplify`: clean up the feature diff (reuse, quality, efficiency) after verification passes, before `clean-comments` and the Post-feature Checkpoint. Bundled with this plugin so it works on Cursor and Codex too, not just Claude Code's own built-in `/simplify`.
- `clean-comments`: after `simplify`, strip narrative comments on the feature diff files only (not a full-repo scan). Keeps gotchas/invariants; optional minimal module header. Bundled with this plugin.
- `test-guide`: audit test usefulness whenever implementation adds tests or changes domain rules, validation, persistence, archive/status behavior, hierarchy movement, or API contracts.
- `commit` / `create-pr`: delivery.
- `code-review-and-quality`: multi-axis review (correctness, readability, architecture, security, performance) of a PR/MR **or** a local diff with no PR open. Reports findings; it does not apply fixes — `simplify` owns that, within its own mandate. Formerly `pr-review`.
- `supersede-feature`: fold old/superseded features into the one that replaced them — condense their history into the successor brief, mark them `deprecated` with `superseded_by`, and `git rm` their dead plans (ADRs and briefs are kept).

## References

Load only the reference needed for the current action:

- `references/artifact-policy.md`: decide brief vs PRD vs ADR vs plan.
- `references/workflow-presets.md`: route a request among `turbo`, `fast-contract`, `standard`, and `full`.
- `references/workflow-modes.md`: mode behavior and stop points.
- `references/adr-decision-guide.md`: decide whether a change needs an ADR.
- `references/parallel-work-guide.md`: ownership, write scope, dependency rules.
- `references/subagent-policy.md`: when and how to suggest or launch subagents; also documents the six bundled `Reader` agents for context offload.
- `references/model-tier-policy.md`: abstract tiers (`fast`, `standard`, `high`), defaults by role, escalation, platform model resolution.
- `references/subagent-handoff.md`: wave execution, handoff blocks, merge rules, Coordinator duties.
- `references/cross-repo-handoff.md`: when a feature depends on another repo, generate a ready-to-paste triage prompt for that service.
- `references/issue-tracker-sync.md`: optional post-review mirror of the decomposition into GitHub/GitLab/Jira — opt-in contract, hierarchy, idempotency, and why bulk edits go through the CLI.
- `references/review-checklist.md`: review gates before execution.
- `references/post-feature-checkpoint.md`: post-feature debt checkpoint — garbage (dead code, leftover markers, diff duplication) every feature, plus threshold-gated structural checks (3rd copy, hub growth, first real data integration).
- `references/agents-md-improvements.md`: post-feature knowledge capture — from what the feature applied, propose durable additions to the project `AGENTS.md` (convention, command, gotcha, rule). Propose, never apply inside the feature's commit.
- `references/external-wait.md`: optional post-PR/deploy poll (CI, smoke) — host-agnostic contract; prefer CLI `--watch`, else scheduler/`/loop`.

## Templates

Use templates as output shapes, adapting paths only when the user or repository already has a stronger convention:

- `templates/feature-index.md`
- `templates/feature-brief.md`
- `templates/prd.md`
- `templates/adr.md`
- `templates/implementation-plan.md`
- `templates/subagent-task.md`
- `templates/review-findings-section.md` (section block — append to the plan, never a standalone file)
