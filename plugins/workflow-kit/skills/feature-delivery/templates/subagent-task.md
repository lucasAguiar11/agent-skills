# Subagent Task - <Workstream> - <Role> - <Objective>

## Role

Scout | Planner | Worker | Reviewer | Validator | Verifier | Reader

## Workstream

Example: A

## Wave

Example: 1

## Model Tier

fast | standard | high

Resolve at launch using `references/model-tier-policy.md`. Optional explicit `model_override` when the user or plan already named a host model.

## Resolved Host Model

Host:
Resolved model:
Fallback:

For Codex, record the resolved Codex model when the host can select one. When it
cannot, state `Model tier: <tier> — reason: <risk or role>` in the task header.

## Cost Profile

economy | balanced | quality

## Model Override Scope

workers | wave | all (default: `workers` for a user-level model preference)

## Reasoning Effort

low | medium | high (normally inherited from the model tier)

## Objective

State the bounded outcome.

## Context

Feature:
Plan:
Task ref:
Relevant docs:

## Allowed Write Paths

- None for read-only roles.

## Read-Only Paths

- `path/**`

## Forbidden Paths

- `path/**`

## Inputs

- Input document or code path.

## Release Invariants (Required for Workers changing behavior)

- Condition that must always hold:
- Focused test scenario proving it:

List 3–5 for an existing approved plan. A missing invariant or test mapping is
a stop condition before code changes.

## Expected Output

- Summary.
- Files changed, if any.
- Evidence.
- Open questions.

## Test Integrity (Required for any role that touches code)

Test edits are the last resort. Tests that passed before this task are a protected baseline, and a new test you write is protected too once it has run red: a red test means fix the code, not the test. Prefer a production change that keeps existing tests untouched (compatible signature, default argument); if one change breaks many tests, stop and rethink the change. Write a new test's expected values from the requirement before running it. Do not delete, skip, or weaken a test (or its runner/CI config) to make your change pass. A protected test may change only as `mechanical` (setup only — constructor argument, required fixture field, import — no assertion touched), `feature-driven` (maps to this task's documented contract change, proven red-green), or `test-was-wrong` (stop for approval first). Report every such change in the handoff; an unmapped test edit is an `escape-hatch`: stop instead. See `test-guide` Test Integrity Gate.

## Verification

- Command:
- Expected result:

## Stop Conditions

- Needs to write outside allowed paths.
- Missing dependency or contract.
- Verification fails twice.
- Shared contract not agreed when required.
- A protected test (baseline, or new after its first red run) would need to be deleted, skipped, weakened, or changed without a `mechanical` reason or a documented contract mapping (`escape-hatch`).

## Handoff (Required)

Return this block to the Integration Coordinator:

```md
## Handoff - <Workstream> - <Role>

Status: completed | blocked | failed
Workstream:
Wave:

Summary:
- ...

Files changed:
- path (create|modify|delete)

Test changes:
- none | <test path>: mechanical (setup only: <what>) | feature-driven (mapped to task <ref>, red-green proven) | test-was-wrong (approved) | escape-hatch (STOPPED — not applied)

Invariant evidence:
- <invariant> — <focused test command/result>

Evidence:
- command: (full suite / package)
- result: (N passed, M skipped — account for skips)

Open questions:
- ...

Stop reason:
- only when status is blocked or failed
```

## Launch Metadata

Use when the parent agent launches this task through the Task tool:

- subagent_type: explore | generalPurpose | shell | ci-investigator
- model_tier: fast | standard | high
- model: optional resolved slug when host supports explicit model selection
- model_override_scope: workers | wave | all
- reasoning_effort: low | medium | high
- readonly: yes | no
- fork_turns: none by default; inherit only when the task explicitly needs parent context
- run_in_background: prefer false for Workers unless user asked for background execution
