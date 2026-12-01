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
