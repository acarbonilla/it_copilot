# IC-P2-M1-01 — Copilot foundation

TTDM Core Operational Standard V1.1. L3 CONTROLLED. TEAE-IC-P2-M1-01 authorized WP2–WP4 on baseline `7bcd0c8087937867dbbeecf6d09108c335773b94`, branch `feature/phase2-copilot-foundation`. The PO-approved inputs are Phase 2 G1, the consolidated M1 specification, MVC, SI-01–SI-11, the exact migration design, SOL R1–R4, whole-answer suppression, legacy citation Option A and the critical audit requirement. The implementation and migration-design task records carry the approval details.

## Behavior and security

`COPILOT_GENERATION_MODE=disabled` preserves existing references-only behavior. Only exact `mock` enables local extractive generation. Any unsupported value follows disabled behavior. Both existing external-provider gates remain false. The mock returns a bounded excerpt of the highest-ranked released evidence and its selected citation. Text remains inert and the workspace labels the result as simulated. Citation IDs for generated answers are scoped to the assistant message, and the protocol validates current-turn membership, bounds and duplicates. References-only fallback retains the existing citation presentation.

The answer, citations, full contributing source list and critical `copilot.mock_answer_generated` audit commit in the turn transaction. The audit uses the existing private-resource target and assistant message ID. It excludes questions, answers, document metadata and manifests. Critical audit failure rolls back the turn. Controlled generator failures yield references only. Source validation and infrastructure failures have separate fail-closed paths.

The backend stores one canonical, signed manifest per successful answer. Its sources contain only document UUID, version UUID and verified source digest. The signature binds the full list, content, citations and message identity, detecting truncated or altered manifests. A change to the Django signing key suppresses existing mock answers unless explicitly addressed. POST and history share authorization-aware serialization. A failed check suppresses the whole answer and its citations without deleting it. Work is deduplicated within each request and passed to the existing F-03 release service in batches of at most 40. The outer transaction uses publication guard, user and conversation locks before evidence release and retains the locks through payload materialization. At the current defaults, 100 messages permit at most 50 successful mock answers and at most 400 distinct source tuples. That worst-case native integrity I/O and lock cost requires verification. No cross-request authorization cache, direct artifact access, Vault dependency or external generator is added.

Legacy citation Option A retains references-only snapshots. Those snapshots lack full digest-backed provenance and do not receive the mock-answer integrity guarantee.

## Migration and cutover

- `copilot.0004_copilotmessage_generation_metadata` adds non-null varchar(16) generation mode defaulting to `DISABLED`, nullable JSON generation evidence, and `copilot_message_generation_state`. No backfill program or change to FULLTEXT, chunk collation, document artifacts or Vault schema.
- `security_audit.0013_copilot_mock_answer_audit` extends the controlled action choices and database check. It can remain applied if Copilot is reversed. Reversing the audit vocabulary with matching retained audit events would fail the older action constraint and requires a separate disposition.
- Stop application readers and writers for native migration cutover and reversal. Old writers may lack the new column and the old reader cannot enforce evidence authorization. The reverse guard runs before DDL and blocks on any mock row with content or evidence. A permitted reverse loses mock-attempt classification for references-only fallback rows. Reapply sets generation mode back to disabled for legacy rows and fallback rows.
- MySQL DDL can commit before the migration recorder updates. After interruption, keep readers and writers stopped, reconcile actual columns and check definitions against migration state, and obtain a reviewed recovery plan. Recreate only the positively identified disposable schema during verification. Never blindly fake migration state or remove authorization metadata from protected answers.

## Verification record

All backend commands used the existing Python environment, `config.settings.test` and in-memory SQLite unless stated otherwise. Frontend commands used the feature worktree and lockfile dependencies installed from cache with `npm ci --offline --no-audit --ignore-scripts`.

| MVC | Classification and observed evidence |
| --- | --- |
| A, B01–B06, C07, AUD-01, SI11-01–05 | CURRENT. Focused Django tests cover determinism, protocol failures, audit rollback, history, POST suppression, manifest tampering and real F-03 verification after uncited source withdrawal and selected source integrity failure. |
| B07–B10, MIG-01–04 | CURRENT SQLite evidence for historical preservation, eligible reverse, guard and reapply. `manage.py sqlmigrate copilot 0004` generated only SQLite SQL. MISSING native MySQL apply, reverse, reapply, index/collation comparison and concurrency. |
| C01–C06, E01–E03 | CURRENT for exercised SQLite regressions. Native generated-answer race cases and native lock ordering remain NOT VERIFIED. |
| C08–C11 | CURRENT code inspection and focused checks. No new Vault or artifact-storage imports in generation/serialization, no external transport and audit payload limited to controlled fields. |
| D01–D08 | CURRENT. `npm test` passed 70 tests across 11 files. `node .\node_modules\@playwright\test\cli.js test e2e/copilot-mock.spec.ts --workers=1 --reporter=line` passed one Chromium smoke test on the production build, using intercepted synthetic API responses. Verified keyboard submission, focus, refresh and 4.5:1 answer contrast. The initial run exposed a focus issue, corrected by restoring focus after the composer re-enables. Live browser-to-Django acceptance remains NOT VERIFIED. |
| E04–E07 | CURRENT `manage.py check`, `makemigrations --check --dry-run`, frontend lint and production build with TypeScript. No online npm vulnerability re-audit ran. |
| PERF-01, R4 | CURRENT request-local reuse test with 100 messages and 50 generated answers. MISSING native worst-case resource and contention evidence. |

Core focused command `manage.py test copilot.tests.test_generation copilot.tests.test_retrieval_index.RetrievalIndexTests.test_post_and_history_enforce_current_f03_evidence --noinput -v 2` passed 3 tests before additional focused coverage. `manage.py test copilot --noinput` reported 52 tests, 18 skipped, with no failures. `manage.py test copilot documents security_audit --noinput` reported 179 tests, 28 skipped, with no failures. `manage.py test copilot security_audit vault.tests.test_authorization session_auth --noinput` reported 82 tests, 16 skipped, with no failures. Counts overlap and reflect the source state at each invocation.

A running local MySQL service was found. No task-scoped authenticated connection or schema ownership was established. No native connection was attempted, no native SQL was generated and no native schema was created or modified. Before the native runner starts, verify the effective host and connection provenance and explicitly set both the database and Django TEST.NAME to `it_copilot_p2_m1_test`. Establish ownership before modifying an existing schema. Never use the persistent development database for this run.

## Native verification recovery — 2026-11-30

The starting worktree was clean at `c223abcadc33b533ef4b575d7a31dc03c92fc8fa`. The registered Windows service `MySQL80` was running as PID 4656. The classic MySQL listener at `127.0.0.1:3306` belonged to a different `mysqld` process, PID 5804. Its unauthenticated protocol greeting reported 8.0.37. The greeting established the listener version only. No authenticated server identity, schema query, or migration command was attempted.

The documented Django mechanism is a workspace-local dotenv file or process-scoped `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER` and `MYSQL_PASSWORD`. The feature workspace had only `.env.example`, and no matching connection environment variables or approved task-specific credential profile were found. Schema existence, attribution and privileges therefore remain unknown. Resolution requires confirmation of the intended instance and an approved credential supplied through the task process environment or feature-local configuration. If no suitable account exists, request PO authorization for a local account restricted to `it_copilot_p2_m1_test` with the DDL and DML privileges needed for the disposable lifecycle, including schema create/drop, migrations and index inspection. Grant no protected-schema or global privileges. If the schema exists, establish its task provenance before any writes. Explicitly set both Django database NAME and TEST.NAME to the authorized schema before running tests.

Native migration and FULLTEXT checks, native concurrency, maximum-distinct-source performance and live browser-to-Django acceptance remain MISSING and NOT VERIFIED. Prior SQLite, static and intercepted Chromium results are REUSED for their original scope.

Manifest review confirmed that `generation.py` computes a Django Signer signature using the application's existing signing key and a Copilot-specific salt. Canonical JSON sorts keys and binds the message UUID, answer text, selected citations, mode and full source list. Read-time verification validates the manifest structure and compares signatures in constant time. Source removal, answer or citation mutation, and substitution across message IDs invalidate the signature. Changing the active key suppresses previously signed answers because this comparison uses the active key only. No separate key infrastructure or Vault dependency is introduced. The signature complements the independent F-03 current authorization and integrity check.

The audit migration extends the existing action constraint and depends on the prior audit migration. Its state is independent of Copilot schema reversal. Retained mock audit events would violate the old action constraint, so keep the audit migration applied through a permitted Copilot reversal. Native constraint behavior and any partial-DDL effects remain NOT VERIFIED.

Fresh dependency evidence is CURRENT. `npm audit --json --fetch-retries=0` returned exit 1 with eight moderate findings and zero high or critical findings. The reported dependency chain reaches the transitive `minimatch` advisory through the lint toolchain. No dependency or lockfile changed.

## Review and repository state

Local feature branch only. Publication requires completed mandatory MVC and resolution of any blocking findings. SOL review pending. Focused independent review pending. PO acceptance and merge authorization pending.
