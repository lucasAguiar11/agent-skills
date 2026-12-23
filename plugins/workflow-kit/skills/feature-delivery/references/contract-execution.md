# Contract Execution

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
