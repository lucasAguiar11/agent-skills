# Workflow Modes

Infer the mode from the request.

Before choosing a mode, select a preset from `workflow-presets.md`. Eligible `turbo` requests follow the inline procedure in `SKILL.md` and skip this pipeline. `fast-contract` normally enters `triage` then `execute`; `standard` and `full` use the normal mode pipeline.

## Mode Pipeline and Subagents

| Mode | Default subagent use | Parallelism |
|---|---|---|
| `triage` | Optional Scouts for docs/code/contracts | yes, read-only |
| `plan` | Scout discovery, then Planner artifacts | partial |
| `review` | One bundled Reviewer; split only for distinct evidence or approval gates | yes, read-only |
| `execute` | Coordinator + Workers by implementation wave; Validators in the final validation wave | yes, by wave |
| `update` | Scout impact scan, then Planner diff | usually serial |

Read `references/subagent-policy.md` for role mapping, `references/model-tier-policy.md` for model tiers, and `references/subagent-handoff.md` for launch/handoff rules.

## triage

Use when the user is exploring, unsure, or asking what process to use.

Output:

- request classification;
- recommended artifacts;
- whether ADR is likely needed;
- likely blocking decisions;
- whether subagents may help;
- suggested Scout workstreams if discovery would speed planning;
- a ready-to-paste cross-repo triage prompt when the change depends on another repo (`references/cross-repo-handoff.md`);
- next concrete command or action.

Optional subagents:

| Workstream | Role | Objective |
|---|---|---|
| docs | Scout | Map relevant V1 docs and open questions |
| code | Scout | Map current implementation and impacted modules |
| contracts | Scout | Identify API/persistence/integration boundaries |

Launch Scouts in parallel only when paths are read-only. Stop after recommendation unless the user asks to create files.

### `fast-contract` exit

When triage verifies a published contract and the change fits the `fast-contract` preset, skip `plan` mode. Record the compact contract snapshot and continue directly to `execute` when the user requested implementation. Do not create feature artifacts solely to satisfy this preset.

The coordinator still runs one Validator for substantive work. A `decision_required` finding stops for one user answer, then resumes the same task with one retry. It does not restart triage or plan review unless the answer promotes the work to the standard flow.

## plan

Use when the user asks to prepare, document, plan, or create artifacts.

Steps:

1. Identify or create `feature_id`.
2. Update `docs/features.md`.
3. Run discovery for existing codebases. Use parallel Scouts when multiple areas are unrelated.
4. Create/update feature brief or PRD.
5. Decide whether ADR is needed.
6. Classify open decisions as blocking, non-blocking, or assumptions.
7. If blocking decisions exist, ask the user before finalizing, or create artifacts only as `draft`/`blocked`.
8. Create/update implementation plan using `templates/implementation-plan.md`. For a Level 0 micro-change, keep only `Goal`, `Tasks`, `Verification`, `Risks` (see Plan Weight Rule in `references/artifact-policy.md`).
9. When work can be parallelized, add `Parallelization`, `Wave Schedule`, and `Subagent Launch Spec`. Omit these for single-workstream plans.
10. When the feature depends on another repo, generate the cross-repo triage prompt (`references/cross-repo-handoff.md`) and record the dependency in the plan.
11. Summarize blocking decisions, assumptions, open questions, and suggested execution waves; stop for approval.

Planner subagents may draft PRD/plan/ADR sections, but the parent agent must keep `feature_id`, paths, and repository conventions consistent.

## review

Use when the user asks to validate a plan, PRD, ADR, or feature set.

Check:

- cross-document consistency;
- feature dependencies;
- ownership and write scopes;
- missing acceptance criteria;
- missing verification;
- hidden ADR decisions;
- hidden blocking decisions listed only as open questions;
- `Subagent Launch Spec` completeness when the plan is parallelizable;
- wave order vs task dependencies;
- test usefulness and missing coverage when execution added tests or touched domain rules, validation, persistence, archive/status behavior, hierarchy movement, or API contracts.

For Level 0 / single-workstream plans, skip the parallelization checks (launch spec, wave order) — their absence is correct by design (see Plan Weight Rule in `references/artifact-policy.md`). Do not report missing wave/subagent sections as findings.

Once the plan reaches `Validation: clean` and has 3+ `Task` blocks, offer to mirror the decomposition into the team's issue tracker (`references/issue-tracker-sync.md`). Offer, do not act: creating issues is outward-facing and needs explicit opt-in. If the brief's `issues:` frontmatter already records numbers, the sync updates those issues instead of creating a second set.

**Inside a continuous execution flow, suggest — never ask.** When the user asked for implementation upfront (single-approval rule), a blocking question about the tracker is the interruption that rule removes. Do not stop, do not wait for an answer: keep executing, and add one line to the closing report offering the sync (`Plan has N tasks — want them mirrored to <tracker>? Say the word and I sync.`). The user picks it up after delivery or ignores it. Ask up front only when the user stopped at the plan, or raised issues/tracker themselves.

Use one bundled Reviewer when the same snapshot feeds all review checks.
Split Reviewer subagents only when their evidence sources, write scopes, or
approval gates differ.

| Workstream | Role | Skill | Scope |
|---|---|---|---|
| structure | Reviewer | `review-plan` | full plan consistency |
| tests | Reviewer | `test-guide` | diagnose-only test quality |
| domain | Reviewer | read-only | docs V1 vs plan claims |

Use `review-plan` for implementation plans.
Use `test-guide` for test-quality review.

Output location: append the findings to the plan being reviewed (`docs/plans/<FEATURE-ID>-plan.md` or the phase plan when multi-feature), in a section named `Review Findings` (pre-execute) or `Post-execute Updates` (post-execute). Use `templates/review-findings-section.md` as the shape. **Never** create a separate `*-review*.md` / `*-review-rN.md` file. Repeat rounds add rows or a new dated subsection inside the same section — git history covers the rest.

## execute

Use when the user explicitly asks to execute or implement — including an upfront request that triggered planning in the same flow (single-approval rule, `delivery-planning.md` → `Default Flow`, last step): in that case the plan self-review passing and the decision gate finding no `blocking` decision **are** the approval; set the plan to `approved` and continue without asking again.

For the `fast-contract` preset, the Contract Snapshot replaces the plan and its approval/validation fields. It must include source, request/response/error mapping, write scope, focused verification, final build, and the user's execution request. This preset has one Worker, one Validator, no waves, and no plan status updates.

For a user-named plan that is `approved` with `Validation: clean`, go directly
to `execute`. Do not repeat triage, artifact creation, the decision gate, or
plan review unless the scope, contract, or requirements changed. First extract
3–5 release invariants and map each one to an existing or new focused test;
pass them to the Worker with its allowed write paths and stop conditions.

The parent agent is the **Integration Coordinator**. Read `references/subagent-handoff.md` before launching work.

Steps:

1. Read the plan and confirm status is `approved` or `in_progress` (or auto-approve per the single-approval rule above). For the `fast-contract` preset, verify the Contract Snapshot instead.
2. For a parallel plan, verify ownership, stop conditions, `Wave Schedule`,
   `Subagent Launch Spec`, and the selected cost profile/override scope. For a
   single-workstream plan, verify only the Task block, Worker scope, release
   invariants, and its focused verification. Contracted work verifies its one
   task and worker scope only.
3. Set plan status to `in_progress` if not already. Contracted work records progress in its task header/issue instead.
4. Run wave 0 only for a recorded contract gap, discovery dependency, or
   pre-review requirement. Do not use it to repeat discovery already captured
   in an approved plan.
5. For each implementation wave:
   - resolve `model_tier`, cost profile, and override scope per launch spec and pass `model` only to roles covered by that scope;
   - launch eligible subagents in parallel;
   - collect handoff blocks;
   - wait for events instead of polling `list_agents`;
   - run focused wave verification; reserve the full suite/build for final verification unless the plan opts in to full checks per wave;
   - update `Wave Execution Log` and print the Team Board;
   - stop if any workstream is `blocked` or `failed`.
6. Run the single post-execution review bundle. If it changes code, rerun only the affected focused test module.
7. Freeze the implementation diff. Launch one `task-validator` per substantive workstream. Revalidate only a workstream with concrete refutation evidence; classify P2 improvements as follow-up work.
8. Run `Final Verification` once on the frozen diff, then run the Post-feature Checkpoint, report AGENTS.md improvement proposals, run `verification-before-completion`, and sync status across `docs/features.md`, the feature brief/PRD, and the plan frontmatter.
9. Optional **External Wait** after commit/PR (or deploy) when the user wants CI/smoke watched — `references/external-wait.md`. Prefer `gh … --watch`; else host scheduler/`/loop`. Skip if no external target.

If the plan has no launch spec and the work is small, the Coordinator may
execute directly without subagents. When that inline delivery is substantive
— touches domain rules, persistence, API/contracts, or a non-trivial diff —
run the review bundle, freeze the diff, then launch one `task-validator` before
`Final Verification`. Treat `refuted` as a concrete defect: fix it, revalidate
once, then stop and ask if it is refuted again. Trivial diffs (a few lines, no
domain/persistence/contract impact) skip validation; inline verification and
the Post-execution Sequence cover them.

If the plan has parallel workstreams but no launch spec, stop and update the plan in `update` mode before continuing.

## update

Use when scope, requirements, decisions, or implementation details changed.

Steps:

1. Find the affected feature artifacts.
2. Optional Scout subagent: map impact across docs, code, tests, and dependent features.
3. Update the source artifact first.
4. Propagate changes to dependent artifacts.
5. Reconcile `Parallelization`, `Wave Schedule`, and `Subagent Launch Spec` when ownership or dependencies changed.
6. Re-run the decision gate.
7. Re-run review before execution.

When the update is the response to a previous review, record the applied changes in the same plan's `Review Findings` or `Post-execute Updates` section (status `applied`, `deferred → <where>`, or `rejected`). Do not open a new review file.
