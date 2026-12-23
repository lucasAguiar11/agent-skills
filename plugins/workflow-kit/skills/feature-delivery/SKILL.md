---
name: feature-delivery
description: Orchestrate lightweight feature delivery for new or existing projects using feature briefs, optional PRDs, optional ADRs, implementation plans, review gates, ownership boundaries, wave-based subagent launch/handoff, and Integration Coordinator execution for parallel human/AI work.
---

# Feature Delivery

Use this skill when the user wants to plan, decompose, document, review, update, or prepare execution for a feature, product change, refactor, architecture change, or scoped bugfix.

The goal is to make delivery easier for humans and AI agents working in parallel, without adding unnecessary ceremony.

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

## Feature ID format

The `<FEATURE-ID>` placeholder used throughout this skill resolves to `F-<id>-<slug>`, never a sequential counter:

- Feature: `F-<id>-<slug>` (e.g. `F-ho6s0-tela-bandeja`). In commits, PRs and conversation the prefix alone (`F-ho6s0`) is enough.
- `<id>` is the creation time as minutes since the Unix epoch (UTC) in base 36: 5 lowercase characters until 2084.
  - Generate: `node -e 'console.log(Math.floor(Date.now()/60000).toString(36))'`, or without Node: `python3 -c 'import time;n=int(time.time()//60);print("".join("0123456789abcdefghijklmnopqrstuvwxyz"[n//36**i%36] for i in range(4,-1,-1)))'`
  - Read back: `node -e 'console.log(new Date(parseInt("ho6s0",36)*60000).toISOString())'`
- `<slug>` is the title in kebab-case, without accents, kept short.
- The feature brief records the calendar date in its frontmatter (`created: YYYY-MM-DD`).
- ADR: `ADR-YYYYMMDD-<slug>` (e.g. `ADR-20260608-historico-global`), where `YYYYMMDD` is the ADR's creation date.

**Why a minute timestamp instead of a counter or the plain date.** A sequential scheme (`FEAT-0001`, `FEAT-0002`, …) races between git worktrees: each worktree scans the same folder, finds the same highest number, and reserves the same next ID — because worktrees share one `.git` but have separate working trees, so neither sees the other's uncommitted artifact. There is no coordination point. A plain date (`FEAT-YYYYMMDD-<slug>`) avoids the race but spends 14 characters before the subject, so file trees truncate the part that identifies the feature, and two features of the same day differ only by slug. The base-36 minute is short, needs no coordination, and sorts chronologically (fixed width; digits sort before letters). Two features only share an `<id>` when created in the same minute in different worktrees; the identical file names then conflict on merge, and the later one generates a new `<id>`.

The rest of this document keeps the `<FEATURE-ID>` placeholder; this section is the single anchor for what that placeholder expands to.

Artifacts that already exist with an older ID (`FEAT-YYYYMMDD-<slug>` or sequential) are **not** renamed unless the user asks. The `F-<id>-<slug>` format applies to features created from now on.

## Development loop

For every preset, load the bundled `incremental-validation` skill once before implementation, including direct fixes and approved plans. Use it at the existing baseline and focused verification steps. Keep small changes inline when allowed. Reuse current evidence across handoffs and preserve the preset's final checks. This adds no wave or approval.

## Default Flow

1. Select the `fast-contract`, `standard`, or `full` preset, then choose the lightest useful artifact set. See `references/workflow-presets.md`. For a cross-repo handoff, load `safe-handoff-execution` before discovery.
2. Record the selected preset, routing evidence, cost profile, and write scope before creating artifacts.
3. For `standard` or `full`, register or update the feature in `docs/features.md`.
4. For `standard` or `full`, create or update `docs/features/<FEATURE-ID>.md`.
5. Create an ADR only for structural or hard-to-reverse decisions. Before finalizing, scan existing ADRs by `scope`/`tags` frontmatter (dispatch the `adr-correlator` reader, or `grep -rl 'scope: "auth"' docs/`) and link any related prior decision in the plan's `adr:` frontmatter and `Dependencies` — do not re-decide something already settled.
6. When discovery shows the feature depends on another repo, generate a ready-to-paste triage prompt for that service (`references/cross-repo-handoff.md`) and record the dependency.
7. Run the decision gate before finalizing the plan.
8. Create or update `docs/plans/<FEATURE-ID>-plan.md`, then run its `Validation` self-check. Loop fixing the plan until `status: clean` — a plan with any `fail` row is `needs-resolve`, not `planned`.
9. Review the plan before implementation. For `full`, this is one consolidated review wave. A second review requires a new blocking decision or a material plan-shape change.
10. When work can run in parallel, add `Parallelization`, `Wave Schedule`, and `Subagent Launch Spec` to the plan.
11. Optionally mirror the decomposition into the team's issue tracker (`references/issue-tracker-sync.md`) — only after `Validation: clean` and after step 10 (the issue bodies read `Depends on` from `Parallelization`/`Wave Schedule`), and only with explicit opt-in. Raise the subject on your own initiative only when the plan has 3+ `Task` blocks; a direct user request overrides that threshold. Inside a continuous execution flow, never stop to ask — carry the offer as one line in the closing report. The artifacts stay the source of truth; the tracker holds pointers.
12. In `execute`, act as Integration Coordinator: resolve model tiers and cost profile, launch subagents by wave, collect handoffs, wait for events instead of polling, update `Wave Execution Log`, print the Team Board (`references/subagent-handoff.md` → Team Board) at wave transitions, and advance after focused wave verification passes. Validators run only after the post-execution review bundle freezes the diff.
13. Run the Post-execution Sequence (below) before commit/PR.
14. **Single-approval rule.** An upfront execution request ("implement X", "executa", "faz a feature") is the approval — plan, self-review, and execute in one continuous flow without re-asking. Only stop for the user when: (a) the decision gate finds a `blocking` decision, (b) plan `Validation` cannot reach `status: clean`, or (c) a Validator refutes the same workstream twice. When the user asked only for a plan, stop after step 9 and wait for approval before executing.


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

## Preset: `fast-contract`

Use this preset instead of the Default Flow when all conditions hold:

- The consumed HTTP/event contract is already published and verified from current source, official docs, or a representative live response.
- The change stays within one consumer feature plus its adapter/host wiring and tests.
- It does not add or change persistence, authentication/authorization, a public contract, a migration, shell/workspace, design system, or a second owned feature module.
- The user asked to implement, or explicitly approves execution after the snapshot below.

Repository `AGENTS.md` rules win. If they require feature artifacts, keep the smallest required artifact set; this track never bypasses a repository safety rule.

### Contract snapshot

Record these items in the task header or existing issue, not in a new PRD/ADR/plan by default:

1. Contract source and retrieval date.
2. Inputs, outputs, state/error mapping, and one representative request.
3. Allowed write paths and read-only dependencies.
4. Focused verification command plus one final build command.

### Execution

1. Run one bounded Worker, or work inline when the diff is trivial.
2. Run one Validator for a substantive diff. Do not add a Planner, Reader, or wave schedule to this track.
3. If the Validator finds an implementation defect, retry the Worker once with those findings.
4. If it finds a product or contract decision, stop once and ask the user one concrete question. After the answer, update the contract snapshot and retry the same Worker once. Do not restart discovery, regenerate artifacts, or re-run plan review unless the answer changes the track eligibility.
5. Run focused tests and compile after the Worker. Run the full build once after the final validated diff. Do not repeat a successful command unless source, configuration, or dependencies changed.
6. Run `simplify` inline on the final diff. Run `clean-comments` only when the diff adds comments. Run `test-guide` only when behavior, persistence, validation, or tests changed. Run `code-review-and-quality` only when the user asks, the Validator did not cover a material risk, or the track was promoted to high risk. Do not launch a second reviewer by default.

Promote to the `standard` or `full` preset when discovery reveals a condition above is false or when a validator exposes a missing or contradictory contract.

When a plan, feature brief, PRD, or ADR is large and you only need part of it, offload the read to a bundled `Reader` agent (`workflow-kit:plan-reader`, `feature-reader`, `adr-reader`, `adr-correlator`, `plan-detail-reader`, `feature-index-reader`) instead of loading the whole file into context. See `references/subagent-policy.md` (Bundled Reader Agents). Read small docs inline — a Reader round-trip only pays off on large ones.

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

## Post-execution Sequence

Run this sequence after focused verification passes and before commit/PR:

1. The Coordinator runs mutating cleanup inline: `simplify`, then
   `clean-comments` on feature diff files only. A Reviewer is always read-only;
   “one review bundle” means one evidence pass, never one general-purpose agent
   that both edits and reviews.
2. Run one read-only review bundle: `code-review-and-quality` when required and
   `test-guide` when behavior or tests changed.
3. If inline cleanup changes code, rerun only the affected focused test module.
4. Freeze the implementation diff. After this point, accept only P0/P1
   defects: a broken contract, failing verification, or a concrete validator
   refutation. Refactors, optimizations, extra coverage, and style improvements
   become follow-up work.
5. Capture the frozen evidence package before launching Validators:
   `git status --short`, the tracked diff/base range, every untracked feature
   path (read as a new file), Task/ownership scope, exact verification
   results, and the classified list of test changes (`test-guide` Test
   Integrity Gate). `git diff` alone is incomplete because it omits untracked files.
6. Run one Validator per substantive workstream with that package. Revalidate
   only the workstream refuted with concrete evidence.
7. Run the integrated final suite/build once on the frozen diff. Compare any
   failure with the pre-edit baseline; never label it pre-existing from memory.
8. Run the Post-feature Checkpoint (`references/post-feature-checkpoint.md`)
   and report its result. A triggered action becomes a separate proposal; do
   not expand the current feature silently.
9. Report AGENTS.md improvement proposals from
   `references/agents-md-improvements.md`; do not edit them silently.
10. Run `verification-before-completion` before claiming completion.
11. Set plan status to `done` only with fresh evidence, and sync status across
   `docs/features.md`, the feature brief/PRD, and the plan frontmatter.
12. **External Wait** is optional after commit/PR or deploy, never inside
   waves or before local verification is green.

## Feature Registration

When registering a feature (step 2):

- Each worktree creates and edits only **its own** `docs/features/<FEATURE-ID>.md`. Never touch another worktree's feature file.
- The row added to the `docs/features.md` table must be inserted **ordered by ID (creation time)**, not appended as a fixed line at the same shared bottom of the table. Two worktrees that both append to the same trailing position produce overlapping edits on the same line and conflict on merge; inserting in ID order means each new row lands at a different position and the index file merges cleanly.

## Review Output Location

Reviews — pre-execute or post-execute — write their findings as a section appended to the plan they are reviewing (`docs/plans/<FEATURE-ID>-plan.md` for a single feature, or the phase-level plan when the review spans multiple features). Use the section name that matches the moment:

- `Review Findings` — pre-execute review of an unapproved plan.
- `Post-execute Updates` — post-execute review after the plan was implemented.

Each finding row must carry: `# / Severity / Area / Finding / Decision / Status` (`applied` / `deferred → <where>` / `rejected`).

Do not create files like `<FEATURE-ID>-review.md`, `<FEATURE-ID>-review-rN.md`, `FASE-X-review.md`, or `FASE-X-review-rN.md`. Repeated review rounds add new rows (or a new dated subsection) to the same plan — git history covers the rest.

## Decision Gate

Before marking a feature or plan as `planned` or ready for review, classify open decisions:

- `blocking`: changes persistence, hierarchy, public/semi-public contracts, domain rules, authentication, authorization, multi-tenancy, migrations, integrations, execution order, or ownership.
- `non-blocking`: can be decided during execution without changing the plan shape or artifact contracts.
- `assumption`: a planner choice that is safe to proceed with and easy to reverse.

If any blocking decision exists, ask the user before finalizing the plan, or create/update artifacts with status `draft` or `blocked` and list the blocker explicitly. Do not hide blockers under generic open questions.

Use status values consistently:

- `draft`: still being shaped.
- `blocked`: cannot be finalized until a decision is made.
- `planned`: complete plan, waiting for approval.
- `approved`: user approved execution.
- `in_progress`: implementation started.
- `done`: implementation and verification completed.

## Modes

Infer the mode from the user's request. If ambiguous, default to `triage`.

- `triage`: classify the request, identify needed artifacts, and propose next step.
- `plan`: create/update feature brief, PRD when needed, ADR when needed, and implementation plan.
- `review`: review an existing feature or plan for consistency, dependencies, ownership, and missing validation. When the review covers an implementation (post-`execute`), it MUST also include a test-quality review using the `test-guide` skill — never report the implementation review as done before running the test review and presenting its `keep/improve/remove/missing` output to the user.
- `execute`: execute an approved plan as Integration Coordinator, launching subagents by wave when the plan defines launch specs, respecting ownership, handoff, and verification gates.
- `update`: update existing artifacts after scope, requirements, or design changes.

### Mode preconditions (self-guiding)

Each mode has an entry condition. When it is not met, do not improvise the missing step — stop and tell the user the exact next action, then wait.

| Mode | Precondition | If missing, stop with |
|---|---|---|
| `plan` | feature registered in `docs/features.md` | "No feature registered — run `triage` first to classify and register." |
| `review` | a plan exists at `docs/plans/<ID>-plan.md` | "No plan to review — run `plan` first." |
| `execute` | plan `status: approved` AND `Validation` status `clean` | "Plan is not approved/clean — run `plan` until Validation is `clean`, then get user approval." |
| `execute` (contracted) | Contract Snapshot complete and user requested implementation | "Contract Snapshot is incomplete — verify the existing contract, write the four snapshot items, then execute." |
| `execute` (parallel) | plan has `Subagent Launch Spec` + `Wave Schedule` | "Plan is parallel but lacks launch spec — update the plan first." |
| `update` | the target artifact exists | "Nothing to update — name the artifact or run `plan`/`triage`." |

Read `references/workflow-modes.md` when the mode is unclear or when switching modes.

## Artifact Selection

Use the smallest artifact set that gives enough clarity:

Start with `references/workflow-presets.md`. The preset selects the delivery shape; the levels below select the artifact weight inside the `standard` and `full` presets.

- Micro change (one logic path, no blocking decision/migration/contract change): inline plan (Level 0 — `Goal`, `Tasks`, `Verification`, `Risks` only).
- Small change: feature brief + plan.
- Medium feature: PRD + plan.
- Structural change: PRD + ADR + plan.
- Existing codebase change: discovery + feature brief/PRD + ADR if needed + plan.

Match section weight to the change: a single-workstream plan omits wave/subagent sections entirely. Read `references/artifact-policy.md` before creating artifacts.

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
- `references/workflow-presets.md`: route a request among `fast-contract`, `standard`, and `full`.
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

## Required Gates

- Do not create an ADR for a trivial or easily reversible choice.
- Do not finalize an ADR with an empty `scope` frontmatter — an unscoped decision is invisible to `adr-correlator` and will be re-decided later.
- Do not enter `plan`, `review`, `execute`, or `update` while its precondition (see Modes → Mode preconditions) is unmet — stop and surface the exact next action instead of improvising. A complete Contract Snapshot is the `execute` precondition for the `fast-contract` preset.
- Do not implement before there is an approved plan, unless the user explicitly asks for a very small direct change or the `fast-contract` preset has a complete Contract Snapshot and execution request.
- Do not mark a plan `planned` or send it for review while its `Validation` status is not `clean`, or while the `Traceability Matrix` (medium+ features) has any `gap` row. Fix the plan and re-run the self-check first.
- Do not invoke an external orchestration skill or add non-required agent roles when the plan is single-workstream. The Orchestration Gate permits at most one bounded Worker plus one Validator for a substantive diff; small work stays inline.
- Do not assign parallel work without non-overlapping write scopes.
- Do not launch parallel Workers across layers without a contract-first gate when shared ports/DTOs/enums/migrations are involved.
- Do not advance to the next wave while any workstream in the current wave is `blocked` or `failed`.
- Do not allow Workers to declare feature completion; only the Integration Coordinator runs final verification and sets status to `done`.
- Do not execute parallel work from an approved plan that lacks `Subagent Launch Spec` and `Wave Schedule`; update the plan first.
- Do not add `Wave Execution Log`, `Wave Schedule`, or `Subagent Launch Spec` to a single-workstream plan. Record execution as a one-line note under `Tasks`; add those sections only when the plan defines actual parallel work.
- Do not launch subagents from a launch spec row that lacks `model_tier`; use `references/model-tier-policy.md` defaults when drafting the plan.
- Require an `Execution Profile` on parallel plans; default it to `balanced`, `workers`, and inherited reasoning when the user did not choose a cost or model preference.
- Do not apply a user-selected model to every role unless the plan records `Override scope: all`; Workers are the default scope.
- Do not poll `list_agents` or emit timer-based Team Boards while a wave is healthy; use the host's event wait and report state changes only.
- Do not give a Reviewer write access. The Coordinator applies `simplify` and `clean-comments` inline before one read-only review bundle.
- Do not launch one post-execution agent per review gate when the same diff, evidence, and approval boundary can be handled by one review bundle.
- For `full`, do not start a second plan-review wave unless a new blocking
  decision or material plan-shape change is recorded in the plan.
- Freeze the implementation diff before Validators and final build. After the
  freeze, P0/P1 defects may be fixed; P2 improvements become follow-up work.
- Run no more than one Validator wave per workstream. Revalidate only a
  workstream with concrete refutation evidence.
- Do not launch a Validator before the frozen evidence package includes status, tracked diff, untracked feature files, ownership scope, and exact verification evidence.
- Do not repeat a successful focused check or final build without a source,
  configuration, or dependency change.
- Do not allow a plan to mutate another feature's owned module without recording the dependency and impact.
- Do not claim completion without fresh verification evidence.
- Do not call a final failure pre-existing without comparable pre-edit full-suite evidence. A failing test file touched by the feature is owned by the feature until proven otherwise; without that proof, keep status `in_progress` or `blocked`.
- Do not set a feature to `done` (or any status change) in only one place. The status in `docs/features.md` (index), the feature brief/PRD, and the plan frontmatter must all match. A status changed in the brief but stale in the index is a defect — sync all three.
- Do not edit a test to make execution green. A red test is fixed in the production code; test edits are the last resort (see `test-guide` Test Integrity Gate). Prefer a production change that keeps existing tests untouched (compatible signature, default argument); many tests breaking from one change means rethink the change, not rewrite the tests. This covers the protected baseline (tests passing before the change) and new tests of the feature after their first red run: write new tests' expected values from the requirement, then fix the code when they fail. Any such test change must be classified — `mechanical` (setup only, no assertion touched), `feature-driven` (mapped to a specific plan task that changes the asserted contract, proven red-green), or `test-was-wrong` (explicit user approval first) — and listed in the handoff and in the plan's `Post-execute Updates`. A test edit that cannot be mapped is an `escape-hatch`: stop, fix the code, and surface it to the user instead of applying it. An unlisted test change in the diff blocks `done`.
- Do not finish an implementation review without invoking `test-guide` to audit the tests changed or added by the feature. Present the `keep/improve/remove/missing` classification, ask explicit approval before modifying any test, and do not mark the review as approved while `missing` items of medium or higher severity remain unaddressed.
- Do not write review output to a separate file. Append `Review Findings` (pre-execute) or `Post-execute Updates` (post-execute) inside the plan being reviewed. Repeat rounds add rows/subsections to the same section — never new `*-review*.md` files.
- Do not declare delivery complete or open a PR without running the Post-feature Checkpoint (`references/post-feature-checkpoint.md`) and reporting its result — clean or triggered. A triggered action is a proposal for its own feature/ADR; executing it inside the current feature's scope is a scope violation.
- Do not run the AGENTS.md improvements step as a silent edit. Proposals from `references/agents-md-improvements.md` are reported (clean or listed) and applied only as their own user-approved change — writing them into the feature's commit is a scope violation.
- Do not skip `simplify` between verification passing and the Post-feature Checkpoint. Run it on the feature diff every time, even when the diff looks small — a triggered checkpoint (e.g. duplication) should already be looking at a diff `simplify` has cleaned up.
- Do not skip `clean-comments` after `simplify` in the Post-execution Sequence. Scope it to the feature diff files only (narrative-comment strip first). Do not treat `simplify`'s "unnecessary comments" pass as a substitute — `clean-comments` owns HTTP/banner/paraphrase cleanup.
- Do not create issues in a tracker without explicit opt-in from the user, and never before the plan reaches `Validation: clean`. Mirroring a moving decomposition means editing every issue again. Confirm tracker, parent, scope, labels and **assignee** in one round before the first create (`references/issue-tracker-sync.md`).
- Do not re-create issues the brief already records in its `issues:` frontmatter block — that block is the only place issue numbers live. The sync is idempotent: numbers present → update; task dropped from the plan → close as `not planned` with a reason and drop its entry. A second parallel set of issues splits the team's history.
- Do not run External Wait inside plan/execute waves or before local verification is green. It is optional and only after commit/PR (or deploy) when an external target exists. Prefer blocking CLI `--watch` over timer loops; cancel the wait on success, fail, or timeout. Do not change code during the wait. Full rules: `references/external-wait.md`.
