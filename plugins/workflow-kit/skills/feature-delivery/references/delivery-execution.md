# Delivery Execution

## Execute an Existing Approved Plan

When the user names an existing feature and asks to execute it, and its plan is
`approved` with `Validation: clean`, enter `execute` immediately:

1. Do not rerun triage, artifact selection, the decision gate, or plan review.
   Read only the relevant Task block plus the contract/design sections that
   constrain it. Reopen those gates only when new evidence contradicts them.
2. Before assigning a Worker, extract 3–5 **release invariants**: conditions
   that must always hold for the changed behavior to be safe. Map each one to
   an existing or new focused test. For example: “without a successful
   association request, opening a box and writing its session are blocked.”
3. Put the invariants, test scenarios, allowed write paths, and stop
   conditions in the Worker handoff. A Worker must make the focused tests pass
   before it reports completion.
4. Use one Worker for a single vertical slice. Do not add a Planner, Reader,
   Wave Schedule, or parallel review merely because the plan already contains
   multiple layers.
5. Run one consolidated post-execution review. A P0/P1 finding returns to the
   same Worker once with the concrete evidence; rerun only the affected focused
   tests, then freeze the diff. Do not start an additional review wave unless
   a new blocking decision or changed contract requires it.

This path removes repeated discovery and review ceremony without removing the
contract, focused tests, or final verification.

## Orchestration Gate

Run this gate before invoking an external orchestration skill or launching any
role not already required by this workflow.

Before launching any subagent, including required Workers and Validators, load
the bundled `fast-subagent-protocol` once for context reuse, role-specific
checkpoints, and safe cancellation. This gate and repository rules still decide
which roles are allowed; the protocol never expands that permission.

**Blocked — sequential plan.** When the approved plan omits `Parallelization`,
`Wave Schedule`, and `Subagent Launch Spec`, do not add Scouts, Planners,
Readers, parallel Reviewers, or another orchestration layer. Execute with at
most one bounded Worker and one Validator for a substantive diff. Small work
stays inline. An external orchestration skill never overrides this gate.

**Pass — real parallel work.** Orchestration is allowed only when all are true:

1. the plan defines at least two genuinely independent workstreams;
2. write scopes do not overlap, or the additional workstreams are read-only;
3. shared contracts and dependencies are fixed before launch;
4. the plan contains the required launch spec and wave schedule.

Default agent budget is two active subagents. A plan that needs more must record
why each additional concurrent role reduces latency or supplies distinct
high-risk evidence. The existence of multiple layers, many files, or a `full`
preset is not evidence of parallelism.

Model tier follows the role, not the feature size. Readers, Scouts, shell
Verifiers, and mechanical Validators stay `fast`; `high` requires an explicit
migration, security, public-contract, or similarly consequential judgment in
that role's launch row.

## Team Model

The flow maps to a delivery team. Use this framing when the user thinks in team roles; each "role" is a stage with an input/output contract, never a persona:

| Team role | Flow equivalent | Where |
|---|---|---|
| PM / Manager | the user + feature brief/PRD | triage, decision gate |
| Techlead | Planner + plan review | plan, `review-plan` |
| Devs | Workers by wave | execute |
| QA per task | Validator (`task-validator`) — adversarial, tries to refute each completed task | final validation wave, per workstream |
| CI | Verifier (verification commands) | wave verification |
| Code review | Post-execution review bundle (`simplify`, `clean-comments`, `code-review-and-quality`, `test-guide` when triggered) | after last wave |
| Delivery coordinator | Integration Coordinator (parent agent) | execute |

During execute, the Coordinator prints the **Team Board** (`references/subagent-handoff.md` → Team Board) at wave transitions so the user can follow who is doing what and which gate is next.
## Cost and latency policy

The default execution profile is `balanced`. Select `economy` when the user
asks for speed, lower cost, or fewer tokens; select `quality` only when the user
asks for it or a recovery requires it.

- A user-selected model applies to Workers by default. It does not silently
  upgrade shell Verifiers, Readers, or mechanical Validators.
- Use `Override scope: wave` or `Override scope: all` only when the user makes
  that scope explicit. Resolve the role's minimum tier before applying the
  preference, so pricing, migration, contract, and security Workers remain
  `high`.
- Prefer `fork_turns: none` and pass only the Task block plus launch row. Use a
  Reader for large documents instead of inheriting the parent conversation.
- Wait for agent events. Do not poll the agent tree or send timer-based status
  messages. The Team Board is printed only at state transitions.
- Run focused wave checks and reserve the full suite/build for final
  verification unless the plan explicitly opts into full checks per wave.
- For `full`, use one plan-review wave and one Validator wave per completed
  workstream. Revalidate only the workstream with a concrete refutation.
- Do not spend a new wait on an already-completed gate. If a reviewer or
  validator has no new evidence, record the existing result and advance.

The plan may record the selection once:

```md
Model preference: <model slug>
Override scope: workers
Reasoning effort: inherit
Cost profile: economy
Verification profile: focused-waves, frozen-diff-final
```

## Pre-edit Baseline Gate

For `standard` or `full` work that changes domain behavior, persistence, a
public contract, migrations, or tests, run the full relevant suite once before
the first code edit when the environment can run it. Record exact failing test
names, passed/failed/skipped counts, and unavailable fixtures in the plan.

A final failure is “pre-existing” only when comparable pre-edit evidence shows
the same test and failure. A test file touched by the feature is feature-owned
until that comparison proves otherwise. Without a comparable baseline, a red
final suite blocks `done`; keep the feature `in_progress` or `blocked`. An
environment blocker discovered before implementation remains explicit in the
plan and closing report.
