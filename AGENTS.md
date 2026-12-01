# Repository engineering instructions

Follow TTDM Core Operational Standard V1.1, the applicable PO decisions and TEAE, and mandatory security and integrity requirements. This file grants no implementation, Git, database destruction, publication, merge, or HOLD-release authority. Apply active HOLDs as issued. A publication or acceptance HOLD still permits safe corrective work already authorized by the TEAE.

- **Rapid:** Use Agile and Lean practices to deliver small, functional slices. Prioritize approved acceptance criteria, reuse existing capabilities, and resolve routine in-scope corrections without additional approvals.
- **Secure:** Apply DevSecOps throughout development. Use least privilege, fresh authorization, fail-closed defaults, and approved audit and integrity boundaries. Keep secrets and private data out of logs, fixtures, diffs, and reports.
- **Safe:** Verify the branch, baseline, worktree, and effective environment before mutations. Preserve user changes, permanent runtime, persistent databases, private artifacts, Vault settings, and database grants. Confirm disposable targets before test writes and obtain applicable authority for destructive operations.
- **Maintainable:** Apply XP practices through focused tests, simple designs, small reviewable changes, and incremental refactoring. Reuse repository patterns and preserve existing contracts and invariants.

Use `apps/api` for Django/DRF, `apps/web` for Next.js, `docs` for living records, and `scripts` for repository automation. Follow applicable nested instructions, including the Next.js guidance in `apps/web/AGENTS.md`. See the root and application READMEs for commands. Prefer new development worktrees under `it_copilot/.worktrees/` when compatible with the TEAE. Keep the permanent runtime separate.

Run risk-proportionate automated checks. Start with affected tests and expand when changes affect shared behavior, migrations, authorization, or concurrency. Use native MySQL for MySQL-specific claims and an authorized disposable schema for writes. Use `npm run validate` for repository structure. Reuse relevant current evidence and record results, gaps, and limitations in the existing living record.

Verify deliverables and final Git state before reporting completion. Escalate material scope changes, unresolved blockers, and decisions requiring authority. Stage, commit, publish, or merge only within granted authority and the applicable workflow. Integration into `main` requires normal PO-controlled finalization.
