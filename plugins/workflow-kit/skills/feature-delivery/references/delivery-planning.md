# Delivery Planning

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

## Artifact Selection

Use the smallest artifact set that gives enough clarity:

Start with `references/workflow-presets.md`. The preset selects the delivery shape; the levels below select the artifact weight inside the `standard` and `full` presets.

- Micro change (one logic path, no blocking decision/migration/contract change): inline plan (Level 0 — `Goal`, `Tasks`, `Verification`, `Risks` only).
- Small change: feature brief + plan.
- Medium feature: PRD + plan.
- Structural change: PRD + ADR + plan.
- Existing codebase change: discovery + feature brief/PRD + ADR if needed + plan.

Match section weight to the change: a single-workstream plan omits wave/subagent sections entirely. Read `references/artifact-policy.md` before creating artifacts.
