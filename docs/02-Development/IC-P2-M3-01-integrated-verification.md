# IC-P2-M3-01 — Integrated verification

## T04 Section 10 reconciliation

**M3 VERIFICATION COMPLETE — READY FOR INDEPENDENT G2.** The original consolidated selection passed **142/142 in 180.165 seconds**, with zero failures, errors or skips. Django found no migrations to apply and preserved the exact disposable schema. Post-run read-only checks matched the preflight inventory and confirmed the FULLTEXT index and M1/M2 audit vocabulary. Protected resources were preserved. The Vault CSRF denial test passed with the same test-transaction autocommit diagnostic noted below. No material gap remains against the supplied Section 10 criteria.

The PO-supplied Section 10 summary resolves the documentation HOLD. MVC-M3-01–07 are local identifiers assigned in the order of that summary. The test baseline is `b47062ac8c989e3e476383541af339cc1302e307`, confirmed by matching the remote main ref to the isolated clone's HEAD. Earlier checkpoints below are historical.

| Local criterion | Evidence |
| --- | --- |
| MVC-M3-01 · F-03 | Native artifact integrity, authorization, revision races and worker fencing. Reuses the corrected 69-test run's quarantine/publication race cases. |
| MVC-M3-02 · F-04 | Native FULLTEXT, current-version release and citation checks, conversation concurrency and disabled-provider behavior. |
| MVC-M3-03 · F-05 | Grant/reveal, owner isolation, atomicity and revocation, plus the forbidden production testing-module import check. |
| MVC-M3-04 · M1/M2 | Mock generation and citation compatibility, private references, concurrency, audit and URL handling. Reuses 18/18 URL vectors, 79/79 frontend tests, lint, TypeScript, and both production flag builds. MVC-M2-11 retains the non-atomic MySQL audit DDL interruption window. |
| MVC-M3-05 · Native MySQL | Restricted-account and disposable-data preflight repeated immediately before execution. Native migration contracts and audit vocabulary checked within the authorized schema. |
| MVC-M3-06 · Browser/security | Reuses Chromium 2/2. Web References exercised live Django on isolated SQLite, including focus and no-fetch behavior. Copilot used intercepted API responses with no live database. F-03 native browser and Vault live browser workflows were not performed. The bounded browser requirement is covered by the two exercised paths, with F-03 and Vault security boundaries verified in native API/service tests. The supplied Section 10 criteria identify no security claim that requires either additional browser workflow. MVC-M2-16 remains. |
| MVC-M3-07 · Living evidence | The checkpoints record the baseline, commands, outcomes, limitations and risks. Independent SOL G2 is complete. Final PO acceptance remains pending. The record stays isolated for review. |

T04 reused the original 14 test labels listed below. In the isolated API directory, an in-memory driver piped to the existing venv's `python.exe -u -B -` checked the server UUID, account, exact grants, role and table counts before calling the serial `FixtureRunner(verbosity=2, interactive=False, keepdb=True, parallel=0)`. Django `NAME`, `TEST.NAME` and the resolved test name all matched `it_copilot_p2_m2_test`. Only migration metadata and two guard tables held rows before execution. The driver seeded the missing publication guard after database setup and injected a synthetic Vault grant pepper into the test process. The same authorization and isolation boundaries applied throughout.

## Independent G2 disposition

**G2 PASS WITH DOCUMENTED LIMITATIONS. Final Phase 2 PO acceptance is pending.**

| Criterion | Disposition | Independent review basis |
| --- | --- | --- |
| MVC-M3-01 · F-03 | PASS | Inspected artifact integrity, quarantine and publication races, revisions, job fencing, and authorization. The operator's corrected 69-test run supplies the additional quarantine race evidence. |
| MVC-M3-02 · F-04 | PASS | Inspected current-version release, citations, conversation concurrency, and disabled-provider assertions. Independently confirmed the native FULLTEXT index. |
| MVC-M3-03 · F-05 | PASS | Inspected grant isolation, reauthentication and reveal, owner denial, revocation, and forbidden-import assertions. The Vault CSRF case's autocommit diagnostic limits its denial-audit evidence. Separate native tests cover critical audit rollback. |
| MVC-M3-04 · M1/M2 | PASS WITH LIMITATION | Inspected mock determinism, citations, persistence, fallback, ownership, revision, and audit assertions. Independently reproduced frontend 79/79 and URL vectors 18/18. MVC-M2-11 retains the non-atomic MySQL audit-constraint replacement window. |
| MVC-M3-05 · Native MySQL | PASS WITH LIMITATION | Read-only review independently verified fixture identity, restricted grants, exact database names, inventory, FULLTEXT, and audit vocabulary. The operator transcript supplies migration execution and schema-preservation evidence. Present-state inspection cannot establish a complete historical mutation ledger. |
| MVC-M3-06 · Browser/security | PASS WITH LIMITATION | The operator reported Chromium 2/2. Web References used live Django on disposable SQLite. Copilot intercepted API responses and used no database. MVC-M2-16 retains the backend distinction. F-03 native browser and Vault live browser were not performed. The independently inspected browser specs and native API/service coverage support the bounded Section 10 scope. |
| MVC-M3-07 · Living evidence | PASS WITH LIMITATION | G2 recorded the exact baseline and a low-severity documentation finding. G2-DOC-01 labels the superseded statements in place and preserves the execution history. |

The independent review reproduced discovery of exactly 142 tests from the recorded labels. The operator's transcript supplies the consolidated 142/142 result in 180.165 seconds with zero failures, errors, or skips, both production flag builds, and Chromium 2/2. G2 inspected the fixture corrections and feature guards, confirmed the retained flag-off artifact rendered the not-found page, and performed no database-mutating rerun.

## IC-P2-M3-DB-REUSE-01 execution

The PO approved fixture reuse under IC-P2-M3-DB-REUSE-01. Remote main and the isolated clone matched `b47062ac8c989e3e476383541af339cc1302e307`. This section supersedes the earlier fixture and execution HOLDs. At this checkpoint, Section 10 reconciliation was on HOLD pending the source text. **Superseded by T04**, which reconciled the PO-supplied Section 10 areas.

Read-only checks matched MySQL 8.0.37 at `127.0.0.1:3306`, UUID `1b8481b8-327c-11ef-8c30-48ba4e5cb50d`, account `it_copilot_m2_test@127.0.0.1`, schema `it_copilot_p2_m2_test`, role NONE, global USAGE and only SELECT, INSERT, UPDATE, DELETE, CREATE, DROP, REFERENCES, INDEX and ALTER on that schema. Five connection values came from the approved M2 profile in process. Table counts found 40 tables with rows only in Django metadata and two migration-seeded guard tables. The two Django names and resolved test name were pinned to the exact schema. The runner used `config.settings.local` and `DiscoverRunner(verbosity=2, interactive=False, keepdb=True, parallel=0)`. Post-run checks reproduced the original inventory of 53 migrations, 36 content types, 144 permissions and two guard rows, with application records empty. The native FULLTEXT index and M1/M2 audit constraint vocabulary remained present.

| Provisional MVC-M3 area | Fresh evidence | Disposition |
| --- | --- | --- |
| F-03 | Artifact integrity, quarantine and publication races, stale-worker fencing, single-winner revisions and authorization. | PASS after fixture correction |
| F-04 | Native FULLTEXT and retrieval release races, citations and history, concurrent turns and disabled provider. | PASS |
| F-05 | Grant/reveal API, owner isolation, atomic grant and audit behavior, and native revocation races. | PASS after fixture correction |
| M1 | Deterministic mock protocol, guarded persistence and migration compatibility. | PASS |
| M2 | 14/14 native private-reference tests covering revisions, audit, URL vectors and capacity races. | PASS WITH LIMITATION. MVC-M2-11 retains its non-atomic MySQL audit DDL window. |
| Frontend | 79/79 tests across 12 files, lint, TypeScript, and both flag builds. Source inspection confirmed page and navigation guards. The flag-off build rendered the not-found page. | PASS |
| Browser and cross-domain boundaries | Chromium 2/2, native authorization matrix and migration contracts. Web References used live Django on disposable SQLite. Copilot used intercepted API responses with no database. | PASS WITH LIMITATION for the exercised paths. F-03 native browser and live Vault browser were outside this run. MVC-M2-16 remains. |

The native invocation piped a transient Python driver to the existing venv's `python.exe -B -`. The first `run_tests` labels were `documents.tests.test_storage`, `documents.tests.test_api`, `documents.tests.test_policies`, `documents.tests.test_jobs`, `documents.tests.test_concurrency`, `copilot`, `vault.tests.test_api`, `vault.tests.test_authorization`, `vault.tests.test_grant_authorization`, `vault.tests.test_revocation`, `web_references`, `security_audit.tests.test_authorization_matrix`, `documents.tests.test_migrations`, and `security_audit.tests.test_migrations`. It ran 142 tests in 329.710 seconds with 12 failures, 10 errors and zero skips. Documents required a migration-seeded publication guard removed by prior test flush. Vault grant API setup returned 503 when the isolated environment lacked a grant pepper.

The corrected driver seeded the publication guard in `setup_databases` and supplied a synthetic process-local grant pepper. It reran `documents.tests.test_api`, `documents.tests.test_jobs`, `documents.tests.test_reconciliation`, `vault.tests.test_api`, `vault.tests.test_authorization`, `vault.tests.test_grant_authorization`, and `vault.tests.test_revocation`. All 69 passed in 148.403 seconds with zero skips. This resolves the affected suite failures and adds quarantine coverage. At this checkpoint, the original 142-test selection had yet to pass in one run. **Superseded by T04**, which recorded the consolidated 142/142 pass. A Vault CSRF denial-audit diagnostic reported autocommit unavailable inside Django's test transaction. Native audit rollback checks passed.

Frontend commands were `npm ci --offline --no-audit --no-fund`, `npm test -- --maxWorkers=1`, `npm run lint`, `npm run typecheck`, and `npm run build` with `NEXT_PUBLIC_WEB_REFERENCES_ENABLED` set to `true` and `false` in separate runs. Both builds used the isolated loopback API URL. `node node_modules/@playwright/test/cli.js test e2e/web-references-live.spec.ts e2e/copilot-mock.spec.ts --workers=1 --reporter=line` passed 2/2 in 7.0 seconds with zero skips. The fixture listeners were stopped and checked. The earlier 19 repository checks and 18 shared URL vectors are reused at the same SHA. The native and frontend suites and both browser checks above are fresh evidence.

All native writes were limited to the provisioned disposable schema. Protected resources and existing worktrees were preserved. Section 10 reconciliation and independent SOL G2 were pending at this checkpoint. **Superseded by T04 and the independent G2 disposition above.**

## Initial verification checkpoint

2026-12-02 · TTDM V1.1 L3 CONTROLLED · WP7 · **Historical HOLD — superseded by T04**

Remote `main` resolved to `b47062ac8c989e3e476383541af339cc1302e307` using `git ls-remote origin refs/heads/main`. A separate clean clone at `.worktrees/verify-m3-b47062a` matched that SHA. The original checkout and existing worktrees were preserved. `git diff --stat 44f6e32 HEAD` showed only the M2 living record changed since the prior tested baseline.

## Provisional execution contract

The seven rows below reflect T02 and T03 of the authorization brief. Section 10 of the Phase 2 Master Plan V1.1 draft was unavailable in the repository and accessible Pages and Drive search. Official MVC-M3 identifiers and acceptance criteria require reconciliation against that section. **Superseded by T04.** The rows preserve the initial execution contract.

| Area | Existing tests and minimum acceptance | Evidence and disposition |
| --- | --- | --- |
| F-03 artifacts and authorization | `documents.tests.test_storage`, `test_api`, `test_policies`. Private artifacts stay private and release follows current authorization. | HOLD. Fresh integrated evidence pending. |
| F-04 retrieval, citations and conversations | `copilot.tests.test_retrieval_index`, `test_mysql`, `test_conversations`, `test_conversation_mysql`, `test_generation`. Retrieval and citations respect source authorization, and conversation turns and history remain consistent. | HOLD. Prior Copilot evidence applies to unchanged code, with integrated rerun pending. |
| F-05 Vault | `vault.tests.test_authorization`, `test_api`, `test_grant_authorization`, `test_revocation`. Denials disclose no secrets, authorized reveal requires a valid grant, and revocation blocks reuse. | HOLD. Fresh integrated evidence pending. |
| M1 simulated generation | `copilot.tests.test_generation`, `test_generation_migration`. Mock generation stays bounded, preserves source authorization and audit semantics, and uses no external provider. | HOLD. Prior native Copilot suite passed 52/52. |
| M2 private references | `web_references`. Owner boundaries, audit rollback and revision/capacity serialization hold. | PASS WITH LIMITATION for the M2 domain alone. Reused 14/14 native tests and 1/1 SQLite Chromium from the unchanged code baseline. An M3 backend rerun is pending. |
| Frontend gating and focus | Dashboard, Documents, Copilot, Vault and Web References component tests, lint and typecheck. Only gated navigation is exposed and focus remains predictable during editing and confirmation. | HOLD pending frontend verification. |
| Integrated browser and API flows | Existing Documents, Copilot mock and Web References Playwright specs, plus Vault authorization/reveal evidence from its API and UI suites. Confirm permitted flows succeed, denied flows preserve privacy, and record database engine and mocks. | HOLD. Prior M2 browser result used isolated SQLite. No new live browser run. |

## New evidence and SOL G2 handoff

- `npm run validate` passed 19 structure checks and the example-environment secret-pattern check.
- `node scripts/verify-web-reference-urls.mjs` passed 18/18 shared URL vectors.
- Frontend setup remained incomplete during this checkpoint. `npm ci --offline --no-audit --no-fund` had not completed when `npm test -- --maxWorkers=1` failed to find Vitest. A direct Vitest invocation started against the partial install but did not provide valid suite results. Integrated frontend checks require a completed install and rerun. Previous M2 evidence includes 8/8 component tests, lint, TypeScript, a flagged production build and source inspection of both page and navigation gates.
- No database-mutating execution, live browser fixture creation or protected resource access occurred. The M2 database authorization was excluded from M3 execution. The prior M2 limitations remain applicable: MySQL audit-constraint replacement has a non-atomic interruption window, and Chromium SQLite evidence is separate from native MySQL evidence.
- To close the HOLD, reconcile this draft against approved Section 10 and obtain explicit approval for a verified M3 disposable backend and browser fixture. Native-only tests require an approved native database. Record executed commands, per-suite counts, skips and any mismatches for independent SOL G2 reconciliation. **Superseded by IC-P2-M3-DB-REUSE-01 and T04.**
