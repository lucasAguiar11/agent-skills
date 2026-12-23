# Delivery Closeout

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
