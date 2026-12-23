# Delivery Gates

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
