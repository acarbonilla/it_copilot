# IC-P2-M2-01 — Private Web Documentation

The PO authorized WP5 and WP6 under TEAE-IC-P2-M2-01 and TTDM V1.1, L3 CONTROLLED. The feature worktree and branch `feature/phase2-web-references` started at `64134eb76f5e87a69dc32bd709565846d6c2d1d3`. Scope is owner-private reference management. M3, sharing, indexing, remote content, background fetching, external providers, and protected environment changes are outside scope.

## Ratified V1.1 decisions

- **D01–D05.** Strip fragments. Save HTTPS domain URLs only. Hard delete with critical audit. Limits are URL 2,048, title 200, notes 2,000, 500 records per owner, 25 records per page by default and 100 maximum. Use existing storage protection with no Vault integration.
- **D06.** PATCH and DELETE require one strong `"rev-N"` token in `If-Match`. Missing is 428, malformed is 400, stale is 412. The owner and record are checked first. Missing or cross-owner records return generic 404. Capacity conflict returns 409. Resource representations include revision and detail and update responses include ETags.
- **D07.** Require a multi-label ASCII DNS-style host. Reject Unicode and punycode labels, trailing dots, credentials, encoded authority, backslashes, numeric host forms, IP literals, localhost, and ports other than implicit or explicit 443. Block `local`, `localhost`, `test`, `example`, `invalid`, `onion`, `internal`, and `home.arpa` and their subdomains. Lowercase scheme and host, omit explicit 443, strip fragments, and preserve path and query order and duplicates. Ambiguous dot segments are rejected. The policy is syntactic. Browser/server equivalence needs evidence.
- **D08.** Lock the fresh owner row first for every mutation, then the owned reference row when applicable. Evaluate capacity or revision within the transaction. Mutation and critical audit commit together. The native 499-to-500 test requires exactly one creation, one conflict, exactly 500 rows and one success audit. Delete/create share owner serialization.
- **D09.** Model reversal checks retained rows before DDL. Audit constraint reversal checks retained M2 actions before DDL. Verify reverse/reapply only on the authorized disposable schema. Historical audit migration `0013` remains intact and must never be reversed with retained mock audit events.

## Implementation

`web_references` adds the UUID owner-protected model and the owner/created/id listing index. Account deactivation preserves records and denies access. The collection and detail routes at `/api/v1/web-references` use session authentication, CSRF, strict mutation allowlists, and private no-store responses. Audit uses only controlled action, actor, opaque reference UUID, and outcome. The API uses existing audit infrastructure and has no Vault, F-03, Copilot, or transport dependencies. The dashboard entry and page remain gated by `NEXT_PUBLIC_WEB_REFERENCES_ENABLED=true`, for isolated verification and later feature activation.

The frontend supports personal paging, add and edit forms, deletion confirmation, conflict and capacity feedback, stale detail rejection, and a synchronous duplicate-mutation latch. Displayed URLs are inert form values. Credentials guidance points users to Vault without importing any Vault code.

## MVC checkpoint

Backend execution used `manage.py test web_references --settings=config.settings.test --noinput` with in-memory SQLite. Nine tests passed and three native-only tests were skipped. `makemigrations --check --dry-run --settings=config.settings.test` reported no drift. The targeted portable Copilot generation, security-audit, and Vault authorization run passed 28/28. Native schema `it_copilot_p2_m2_test` has no verified task-scoped credentials, server identity or ownership in this session. No MySQL connection or write occurred.

Frontend lint, `tsc --noEmit`, and `npm run build` passed. Root `npm run validate` passed. The last full Vitest execution reported 72/75 passing, including all four M2 tests. Three existing Vault cases had timeout or rendering failures in that run. The earlier targeted serial run passed all 16 Vault cases and all three M2 tests then present. Broader frontend regression evidence is mixed. No Vault behavior or tests were changed.

Live Chromium passed 1/1 using `node node_modules/@playwright/test/cli.js test e2e/web-references-live.spec.ts --workers=1 --reporter=line`. This used isolated loopback Next.js and Django instances on 3192 and 8192, an ignored task-local SQLite fixture, and a synthetic account. The run covered keyboard entry to the form, focus, authenticated create/edit/delete, canonical saved URL and inert notes. Browser routing observed no requests to the saved host. Both isolated processes were stopped. This evidence does not establish native MySQL integration.

| MVC | Evidence and status |
| --- | --- |
| 01 | CURRENT portable API CRUD and revision test in `web_references/tests.py`. |
| 02–03 | CURRENT portable elevated cross-owner denial, owner count isolation, and lifecycle checks. |
| 04 | CURRENT portable normalization/blocklist matrix. Four accepted inputs matched Node WHATWG URL output, including duplicate query values, default port, percent escapes, and empty query. Chromium verified one accepted canonical value end to end. |
| 05 | CURRENT portable network/DNS denial mocks, source inspection, and live Chromium observation for the saved origin. |
| 06 | CURRENT portable limits and pagination tests. MISSING native capacity and delete/create race execution. |
| 07 | CURRENT portable CSRF and field injection tests. |
| 08 | CURRENT portable stale precondition tests. MISSING native concurrent revision test execution. |
| 09 | CURRENT portable audit failure rollback for all mutations and success event counts. Audit confidentiality inspected in source. |
| 10 | CURRENT portable deactivation/reactivation and owner FK protection. |
| 11 | CURRENT portable empty reversal/reapply and populated reversal-guard regression. MISSING native DDL and constraint behavior. |
| 12–13 | CURRENT four M2 component tests for create, revision conflict, confirmed delete, stale details, duplicate submission, and capacity. |
| 14 | CURRENT component and browser observations for inert rendering, labels, keyboard form activation and focus restoration. Broader automated accessibility auditing remains unverified. |
| 15 | CURRENT dependency inspection, 28 portable backend regressions, 10 portable F-03/F-04 retrieval regressions in the combined 22-case M2/retrieval run (19 passed, three native M2 skips), and focused Vault frontend pass. Broader frontend results remain mixed. |
| 16 | CURRENT live browser-to-Django SQLite workflow. Native environment evidence remains open separately. |
| 17 | MISSING native schema ownership and environment verification. |
| 18 | Living record started. G2 and final disposition pending. |

Publication remains pending mandatory evidence. No persistent rollback, schema changes, deployment, merge, or M3 activity is authorized by this checkpoint.

## T02 — Native access preflight and frontend regression

The worktree started clean at `3c02893d24cedd6b53d147c406aba45d86d0b72e`. The approved dotenv source was read only for the five named MySQL variables. Connection values stayed in a short-lived process. An authenticated, read-only connection to `127.0.0.1:3306` identified MySQL 8.0.37, server UUID `1b8481b8-327c-11ef-8c30-48ba4e5cb50d`, and effective account `acarbonilla@localhost`. No default schema was selected. The target `it_copilot_p2_m2_test` was absent. A separate settings-only check asserted that both Django NAME and TEST.NAME resolve to that exact target.

The account has sufficient MySQL privileges in the technical sense, but they are global and include DDL and DML on protected schemas. It is unsuitable for the TEAE's task-scoped mutation boundary. Schema creation and native test execution were withheld. No protected schema, account, or grants were changed. Native portions of MVC-M2-06, 08 and 11 and native environment isolation under MVC-M2-17 remain MISSING. Portable migration and authorization evidence remains REUSED. Approval and handoff of an existing M2-scoped account are needed before schema creation or testing.

The Vault metadata cases used document-wide queries and per-character typing despite testing the submitted payload. They were sensitive to editor timing under suite load. The test-only correction scopes queries to the corresponding editor and reauthentication dialogs and populates the fixtures with input change events. It retains the assertions for all three credential types, including the expected service label and omitted origin. The adjacent pagination test now settles its deferred list response inside React's `act`. No Vault runtime behavior or M2 implementation changed. The focused serial Vault and Web References component run passed 20/20.

The complete frontend suite passed 75/75 with both `npm test -- --maxWorkers=1` and default `npm test`. `npm run lint` passed. This supersedes the mixed frontend evidence under MVC-M2-12, 13 and 15. The earlier production build and live Chromium results are REUSED because runtime code did not change. The other MVC rows retain their previous evidence and limitations. MVC-M2-18 records this checkpoint with native verification and G2 pending. Publication remains on HOLD.

### T03 — Guarded native provisioning

The PO authorized narrowly scoped provisioning of `it_copilot_p2_m2_test` and `it_copilot_m2_test`@`127.0.0.1`. Repository preflight confirmed the expected branch and checkpoint and preserved the pending Vault test and living-record edits. The provisioning brief supplied no explicitly authorized administrative session or credential source. The application credential source approved for T02 does not authorize administrative use in T03.

**PROVISIONING HOLD — ADMINISTRATIVE IDENTITY UNAVAILABLE.** No administrative connection, DDL, account creation, or grant was attempted. No partial provisioning occurred. The T02 MySQL version, server UUID, and schema-absence observation are historical evidence. Current server identity, schema and account absence, and privilege scope remain unverified for T03. Native MVC-M2-06, 08, 11 and 17 remain MISSING. The other MVC rows retain the T02 evidence and limitations, with frontend results REUSED. The existing implementation and publication HOLD remain in place.

### T03-V and native MVC recovery

**T03-V PASS — NATIVE MVC EXECUTION READY.** The operator reported provisioning the dedicated schema and account and confirmed password rotation and the feature-local profile update. Read-only verification matched MySQL 8.0.37 and UUID `1b8481b8-327c-11ef-8c30-48ba4e5cb50d` at `127.0.0.1:3306`. The matched account was `it_copilot_m2_test@127.0.0.1`. The selected and metadata-visible schema was `it_copilot_p2_m2_test`, with zero tables before execution. `SHOW GRANTS` showed global USAGE only and SELECT, INSERT, UPDATE, DELETE, CREATE, DROP, REFERENCES, INDEX and ALTER on the dedicated schema. No active role or other direct grant was present. No administrative connection or provisioning was performed during verification.

The native runner used `config.settings.local` and explicitly asserted host, port, account, authenticated server UUID, and selected schema. Both Django database NAME and TEST.NAME and the backend's resolved test name were `it_copilot_p2_m2_test`. `DiscoverRunner(verbosity=2, interactive=False, keepdb=True)` reused and preserved the operator-provisioned schema. Teardown skips the database drop path with keepdb. No default test-name prefix or parallel database clone was used.

**Native results.** The targeted labels `web_references.tests.NativeReferenceTests` and `web_references.tests.ReferenceMigrationTests` passed 4/4 in 2.704 seconds after forward migration. The complete `web_references` suite passed 12/12 in 2.672 seconds with no skips. The tests verified the 499-to-500 race, one committed success audit, delete/create serialization, concurrent PATCH and stale DELETE, critical audit rollback, ownership and lifecycle isolation, empty reverse/reapply and retained-data and audit-event rejection. Metadata inspection after teardown confirmed the M1 mock audit action, M1 FULLTEXT index and all three M2 audit actions remained in the disposable schema. No operational migration reversal was attempted.

MVC-M2-01–03 and 05–11 now have CURRENT native evidence where applicable. MVC-M2-17 has CURRENT restricted-account and test-lifecycle evidence. MVC-M2-04 retains the portable validation, four-parser-vector comparison and Chromium canonicalization checks. MVC-M2-12–16 retain the verified frontend and integration evidence, including 75/75 serial and parallel, lint, build and Chromium 1/1 against isolated SQLite. Keyboard and focus evidence comes from the Chromium workflow. A comprehensive accessibility audit and native-backed Chromium rerun were not performed. MVC-M2-18 contains the execution record and awaits independent G2 disposition. This native recovery supersedes the provisioning HOLD above. Protected schemas, account grants, existing worktrees and the permanent runtime were untouched.

### SOL-R01 — Anonymous authentication

With the repository's `UNAUTHENTICATED_USER=None` setting, anonymous APIClient requests reproduced HTTP 500 on all five routes or methods with CSRF checks disabled. With CSRF enabled, anonymous collection and detail GET returned 500 and POST, PATCH and DELETE returned 403 before reaching the actor check. The shared guard now accepts a missing DRF user and returns the controlled 401. Dispatch retains the existing CSRF failure envelope for authenticated sessions and allows anonymous requests to reach the denial handler. Existing owner lookup, revision and mutation logic is unchanged.

The focused native run passed 4/4 in 0.306 seconds and the complete `web_references` suite passed 13/13 with no skips in 2.736 seconds using the pinned restricted M2 schema and `keepdb`. The new regression uses an unauthenticated, CSRF-enforcing APIClient for collection GET/POST and detail GET/PATCH/DELETE. It checks the structured private/no-store 401 and verifies no write or audit event. Authenticated CSRF denial, missing and cross-owner responses, and stale revision checks also passed. This updates MVC-M2-02, 03, 07 and 08. Frontend source is unchanged and relevant prior frontend evidence is reused. Independent G2 review remains pending.

### G2-R01 — Focused correction

- **G2-F01 (Medium).** List, detail, and mutation 401 handlers share a private-state reset. It invalidates list and selection request generations and clears rows, selection, draft, and delete confirmation. The regression loads private rows, denies the current detail request, and settles older list and detail requests after denial. Neither result can restore private content. Existing 404, 412 and transient-error behavior remains in scope for the existing paths.
- **G2-F02 (Medium).** HTTPS path canonicalization uses slash-delimited segments, recognizes literal and percent-encoded dot segments, and preserves meaningful separators and percent escapes. UTF-8 path and query serialization matches the WHATWG percent-encode sets for accepted inputs. Authority restrictions remain in force. The length limit applies to the final canonical string. The shared fixture `tests/web-reference-url-vectors.json` compares 18 Python and Node cases, including intentionally stricter M2 rejections where a browser would still parse the URL.
- **G2-F03 (Low).** Confirmation moves focus to Keep reference, cancellation restores focus to Delete reference, and successful deletion still restores focus to Add reference. Component keyboard tests and live Chromium cover these transitions.
- **G2-O01 (Observation).** Audit migration 0015 is unchanged. Its last forward operation is the reverse guard, so reversal checks for retained M2 audit events before any reverse DDL. MySQL can commit constraint removal separately from replacement. An interruption can therefore leave `audit_action_known` missing or the constraint vocabulary inconsistent with the migration recorder.

For suspected interrupted audit DDL, stop affected writers and have the operator verify the server and selected schema. With read-only access, inspect `SHOW CREATE TABLE security_audit_securityauditevent` and use `information_schema.TABLE_CONSTRAINTS` joined to `information_schema.CHECK_CONSTRAINTS` by constraint schema and name to check that `audit_action_known` is present, enforced, and covers the intended M1 and M2 audit actions. Compare the actual DDL to recorded `security_audit` migration entries in `django_migrations`. On mismatch, preserve the observed state and keep writers stopped until a separately authorized operator recovery plan reconciles the constraint and recorder. No automated destructive recovery or persistent rollback is introduced. The M1 audit 0013 retained-event reversal restriction remains in force.

Verification: `node scripts/verify-web-reference-urls.mjs` passed 18 vectors. The full native `web_references` suite passed 14/14 without skips in 3.394 seconds using the pinned restricted account, server UUID, exact NAME and TEST.NAME, and keepdb. This includes the Python shared vectors and final length tests, owner and CSRF behavior, no-fetch, audit rollback, concurrency, and retained-data migration guards. The focused Vitest workspace run passed 5/5. Lint and TypeScript passed. Live Chromium passed 1/1 against isolated SQLite-backed Django and Next.js, including Chromium parser comparison for an encoded dot path, unchanged duplicate query order, no remote request, and keyboard confirmation focus. The isolated services were stopped.

The production build passed with the M2 feature flag enabled. An additional network-free Playwright evaluation of Chromium's URL parser matched all 18 shared vectors.

MVC-M2-01–03 and 05–11 have current native coverage, with the documented migration interruption limitation on 11. MVC-M2-04 now has shared Python, Node, and Chromium vectors and live Chromium parser evidence. MVC-M2-12–14 have current component and browser evidence for the corrected paths. MVC-M2-15 reuses unaffected boundary evidence. MVC-M2-16 has a current live Chromium workflow against isolated SQLite, with native backend coverage recorded separately. MVC-M2-17 retains verified restricted-schema lifecycle evidence. MVC-M2-18 records the correction and awaits focused independent G2 re-review. No protected runtime or database was used.

### G2-R03 — Editor keyboard race

The G2-R02 Medium F03 finding was reproduced deterministically on `91226a6bd8d9d1104b15c725782ee27eaa04421e`. A controlled animation-frame queue held the initial title-focus callback while focus moved to Delete reference. Flushing the old callback moved focus back to Title on the original code, where Enter could submit the edit form.

The workspace now limits deferred focus to the current request generation. A newer focus event cancels queued work, and selection changes, editor dismissal, authorization denial, and unmount invalidate it. A detail response also checks whether focus moved while it was loading before requesting title focus. The browser check exposed a separate timing issue after deletion, where a frame could attempt to focus a still-disabled Add reference control. Post-mutation focus now restores after React commits the enabled button, conditional on there having been no newer focus choice.

The controlled component regression flushes the old frame after Delete gains focus, presses Enter, and verifies confirmation opened without a save. It checks Keep reference, cancellation, successful deletion, replaced and closed editors, focus movement during detail loading, and unmount. The final focused component suite passed 8/8 in each of five runs (40/40 total). Live Chromium held and flushed frames across the competing focus transition and verified that no additional PATCH occurred. The repeated browser scenario passed 2/2 with isolated SQLite-backed Django and Next.js. Native MySQL 14/14 and the 18 shared URL vectors are REUSED. No backend test rerun was needed.

`npm run lint`, `npx --no-install tsc --noEmit`, and the production build with the M2 flag enabled passed. MVC-M2-12 and MVC-M2-14 have current evidence for the corrected keyboard path. MVC-M2-18 records this correction and awaits focused independent F03 re-review. F01, F02 and O01 dispositions carry forward. The browser run uses a disposable SQLite fixture. Native backend evidence remains separate.


### PO acceptance and merge closure — 2026-12-01

The Project Owner formally accepted IC-P2-M2-01 at feature HEAD `ee382c4e8dc53c804cb08a963fc90b37cf930193` after independent G2 **PASS WITH DOCUMENTED LIMITATIONS**, and expressly authorized the PR #40 merge subject to final safeguards. The PO accepted **MVC-M2-11** (non-atomic MySQL audit-check constraint replacement interruption window, with operator-controlled recovery) and **MVC-M2-16** (Chromium E2E on disposable SQLite with native MySQL backend evidence verified separately).

Final GitHub checks before merge: PR #40 was open, mergeable and targeted `main`; HEAD matched the PO-authorized SHA; base `main` was `64134eb76f5e87a69dc32bd709565846d6c2d1d3`. Repository branch data reported `main` as unprotected with no required status checks; the repository rulesets endpoint returned an empty list. GitGuardian Security Checks completed successfully for the head. GitHub PR review state was COMMENTED only (older automated review); no formal APPROVED GitHub review was claimed or required by the observed branch rules. Direct branch-protection detail API access returned 403 for the GitHub integration; the unprotected state was confirmed via the branch metadata endpoint.

The authorized GitHub merge-commit operation succeeded with the exact expected HEAD, producing merge SHA **`6425222ed448d1484b95df0f21cfdbc70862711b`**. Post-merge GitHub reads verified PR #40 closed/merged, `main` at that SHA, and the merge commit with parents `64134eb76f5e87a69dc32bd709565846d6c2d1d3` and `ee382c4e8dc53c804cb08a963fc90b37cf930193`. The merge included the 22 files from the approved PR. M2 is **PO ACCEPTED / MERGED**; G2 evidence is reconciled for MVC-M2-01–18 with the two documented limitations above.

**Post-merge verification scope and evidence status:** Remote GitHub merge identity, branch state, merge ancestry, and presence of the M2 living record were independently verified. Focused backend and frontend test results (native MySQL 14/14, independent workspace 8/8, independent Chromium 1/1) are **pre-merge evidence reused**, not post-merge executions. No local runtime, test database, clean verification worktree or protected resource was accessed by this GitHub-only closure. Targeted post-merge local smoke testing, if required by the operator's closure checklist, remains **NOT EXECUTED / NOT VERIFIED** and must use a separately approved disposable environment.

This documentation-only closure is not deployment, schema migration, feature activation, external provider enablement, or authorization for M3 implementation.


### Post-merge local verification — IC-P2-M2-POSTMERGE-01

**Disposition: M2 POST-MERGE VERIFICATION PASS — READY FOR M3 PLANNING.** This entry publishes the operator's bounded post-merge execution report. It supersedes the previous GitHub-only closure's `NOT EXECUTED / NOT VERIFIED` local-smoke-test status. The original local worktree's uncommitted document text was not directly accessible from this GitHub session; this entry records the reported results without claiming a byte-for-byte copy of that local change.

**Code baseline and isolation.** Verified remote `main` at `44f6e32439d4b6520a3945f730a30edf68d3d33c` with merge commit `6425222ed448d1484b95df0f21cfdbc70862711b` as its direct parent; PR #40's merge commit carries the expected base and accepted-feature parents. Tests ran in detached isolated worktree `.worktrees/m2-postmerge-44f6e32`. The original dirty checkout and all previously existing worktrees were preserved.

**Restricted native MySQL preflight.** Reported MySQL 8.0.37 and expected server UUID; effective account `it_copilot_m2_test@127.0.0.1`; exactly `it_copilot_p2_m2_test` as disposable schema; global `USAGE` plus only the approved schema-local privileges, no active role. Django database `NAME` and `TEST.NAME` were both pinned to the disposable schema, and `keepdb=True` preserved it. After tests, schema inspection found 40 retained tables, required migrations, M1 FULLTEXT index, and M1/M2 audit vocabulary.

| Post-merge check | Operator-reported result |
| --- | --- |
| Native Web References backend | **14/14 PASS**, zero skips, 3.177 seconds |
| Web References component tests | **8/8 PASS** |
| Shared URL normalization vectors | **18/18 PASS** |
| Chromium smoke against isolated SQLite-backed Django | **1/1 PASS**, 4.8 seconds |
| ESLint | **PASS**, zero warnings |
| TypeScript | **PASS** |
| Feature-enabled production build | **PASS** |
| M2 feature gating | **Preserved** |

**Verification corrections.** Three transient harness issues were corrected and subsequent executions passed: one incorrect metadata assertion, one Playwright path mismatch, and one Chromium run built with the default API URL. The operator reported that these were harness adjustments only, without source or schema changes. The isolated service listeners were stopped after verification.

**Retained accepted limitations.** **MVC-M2-11:** MySQL audit check-constraint replacement remains non-atomic under interrupted DDL, with operator-controlled recovery only. **MVC-M2-16:** live Chromium E2E remains SQLite-backed, and native MySQL backend verification remains separately evidenced. These limitations were explicitly accepted by the PO before merge.

**Boundary and closure.** The operator reported no change to protected schemas, permanent runtime, credentials, grants, Vault resources, deployment, or service activation. The local living-record change was the only tracked change in the detached verification worktree and passed `git diff --check`. This GitHub documentation-only publication leaves that local worktree and its uncommitted change untouched; the operator should reconcile its local diff against this published closure before any future cleanup or cherry-pick to avoid duplicate entries. No M3 implementation is authorized by this entry.
