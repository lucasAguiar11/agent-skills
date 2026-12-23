---
name: feature-delivery
description: Orchestrate lightweight feature delivery for new or existing projects using feature briefs, optional PRDs, optional ADRs, implementation plans, review gates, ownership boundaries, wave-based subagent launch/handoff, and Integration Coordinator execution for parallel human/AI work.
---

# Feature Delivery

Use this skill when the user wants to plan, decompose, document, review, update, or prepare execution for a feature, product change, refactor, architecture change, or scoped bugfix.


## Route before loading stages

Read `references/workflow-presets.md` first. Resolve all paths below and in the stage files from this skill's root. Follow repository instructions. For cross-repo handoffs load `safe-handoff-execution` before discovery. Respect the requested mode. Triage, planning and review alone never authorize edits to production code.

## Turbo

Follow the inline Turbo procedure in `incremental-validation` once. If new risk or expanded ownership emerges, re-route with current evidence. Do not downgrade an existing plan. Turbo ends here.

## Other presets

Load `references/delivery-gates.md` for mode preconditions and required gates. Read only the current stage, once, and load the next when entering it.

- Before any delegation, including planning, consult the Orchestration Gate in `references/delivery-execution.md`.
- For `fast-contract`, use `references/contract-execution.md` instead of the standard pipeline. Keep the contracted validation sequence.
- For `standard` and `full` triage, planning, update or plan review, use `references/delivery-planning.md`. Follow its decision gate and single-approval rule. On implementation requests continue to execution when eligible.
- To execute a new or approved plan, use `references/delivery-execution.md` before edits. For the decision gate or registration consult the corresponding section of `references/delivery-planning.md`. Check the pre-edit baseline and run focused checks between waves.
- For post-execution review and completion of standard or full work load `references/delivery-closeout.md`. Freeze the diff and run final checks before claiming completion.
- For installation, templates and related skills consult `references/delivery-catalog.md` only on demand.

## Development loop

For every preset, load the bundled `incremental-validation` skill once before implementation, including direct fixes and approved plans. Use it at the existing baseline and focused verification steps. Keep small changes inline when allowed. Reuse current evidence across handoffs and preserve the preset's final checks. This adds no wave or approval.
