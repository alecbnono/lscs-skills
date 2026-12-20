<!-- Copied from https://animo.li/backend-manual (Google Doc 1bk6a3ljDUl6ijBhUlCduKlwId0QN-qtL3-9lhADuxvs). Edit the Doc, not this file. -->

| La Salle Computer Society Backend Engineering Standard *V2.1.0 \- October 2026 \- 41st LSCS* | ** |
| :---- | ----: |

---

This standard defines the minimum backend application rules for LSCS systems. It covers architecture, APIs, data, security, reliability, testing, release evidence, and handover. Tool setup and deployment procedures belong in project runbooks and the CQA / DevSecOps standard.

## How to use this standard

MUST \= required. SHOULD \= the expected default unless a documented technical reason justifies a different approach. MAY \= optional and project-dependent.

**Engineering rule. Understand the failure a rule prevents. If an exception is needed, document the reason and use the CQA / DevSecOps exception process.**

## 1\. Engineering principles

* Prefer simple, verifiable designs over clever abstractions.
* Protect invariants with validation, constraints, transactions, and explicit concurrency handling.
* Design failure behavior for retries, dependency outages, duplicate requests, and process restarts.
* Emit enough telemetry to investigate production failures without guessing.
* Own the full backend change: implementation, tests, runtime behavior, documentation, and handover.

## 2\. Technology baseline

LSCS standardizes engineering capabilities first and tools second. Healthy existing systems do not need rewrites only to match a preferred framework.

| Capability | LSCS default | Rule |
| :---- | :---- | :---- |
| **Language** | TypeScript (strict) | JavaScript only for an approved constraint |
| **Runtime** | Supported Node.js LTS | Pin the supported major version |
| **HTTP API** | Fastify reference; Express 5 supported | Other frameworks only when justified |
| **Data store** | PostgreSQL preferred; MySQL supported | MongoDB when the document model fits |
| **Testing** | Vitest | Postman is exploratory, not automated evidence |
| **Formatting** | Prettier \+ ESLint | Use shared LSCS config when available |
| **Delivery** | Docker \+ GitHub Actions | Follow CQA / DevSecOps V2.1.0 |

* Use one package manager per repository, commit the lockfile, and pin the supported Node.js major version.
* Add dependencies or infrastructure only for a concrete project need.

**Technology rule. Learn HTTP, SQL, transactions, validation, testing, and failure handling. Framework choices change faster than these skills.**

## 3\. Backend architecture

Keep responsibilities easy to find: handlers own HTTP and boundary validation; services own business rules and transaction coordination; repositories or clients own I/O. Small projects MAY use fewer layers, but business logic SHOULD stay independent of framework request/response objects.

## 4\. TypeScript, boundaries, and API contracts

* New production backends MUST use TypeScript unless an approved project constraint requires JavaScript. Use strict type checking; avoid any and unsafe casts.
* Validate untrusted request data, environment variables, webhooks, and external responses before business logic uses them.
* Use HTTP methods and status codes according to their semantics; paginate collections that can grow.
* Tier 2 and Tier 3 APIs SHOULD publish OpenAPI when other clients or teams depend on the contract.
* Breaking API changes require an explicit compatibility or versioning plan.
* Return consistent, safe client errors; never expose raw exceptions, stack traces, SQL messages, internal paths, or secrets.
* If repeating a request can duplicate an irreversible effect, define idempotency or duplicate-request behavior.

## 5\. Data engineering

### Schema, migrations, and transactions

* Use primary/foreign keys and database constraints for invariants the database can enforce.
* Represent production schema changes with version-controlled migrations; Tier 2 and Tier 3 MUST test them from a realistic previous schema state.
* Put operations that must succeed or fail together in one transaction. Protect read-then-write flows with constraints, atomic statements, locks, or suitable isolation.
* Do not use process-local state to protect a data invariant when the application can run more than one instance.

### Queries and connection pools

* Use parameter binding. Fetch only needed columns, avoid unnecessary SELECT \*, bound growing result sets, and avoid N+1 query patterns.
* Add indexes for real query or integrity needs; inspect query plans for important slow queries before guessing.
* Use one shared pool per application process. Size total possible connections as replicas × pool maximum and leave database headroom for operations.
* Release checked-out connections and close pools during graceful shutdown.

Caching, denormalization, summary tables, or materialized views MAY be added when measured workload justifies them. Document source of truth, freshness, and rebuild behavior.

### Time and numeric correctness

* Store instants with an unambiguous timezone, normally UTC. Treat date-only values and business-local times as separate concepts.
* Use integer minor units or fixed-precision decimal types when floating-point rounding could change correctness.

## 6\. Security and configuration

* Use established authentication libraries or identity providers. Do not design custom cryptography or token formats.
* Every protected operation MUST enforce server-side authorization on the specific action/resource; administrative operations SHOULD use explicit roles or permissions.
* Cookie-based authentication should use Secure, HttpOnly, and an appropriate SameSite policy. New systems that directly store passwords SHOULD use Argon2id through a maintained library.
* Never hard-code real credentials or authentication material in source. Local .env files are local-only and gitignored; .env.example contains names/descriptions, never real values.
* Production secrets come from the approved CQA / DevSecOps secret/configuration system. Validate required configuration before accepting traffic.
* Use parameterized queries, intentional CORS, CSRF protection when applicable, request/upload limits, webhook signature verification, and abuse controls for sensitive or expensive endpoints.
* Treat uploads as untrusted and do not log secrets or sensitive personal data without an approved operational need.

**Security rule. The frontend may improve user experience, but the backend owns security decisions.**

## 7\. Runtime reliability

* Map expected validation, authentication, authorization, domain, and dependency failures to stable client errors. Log unexpected failures with enough context, then return a safe generic response.
* Tier 2 and Tier 3 services SHOULD assign or propagate a request ID in structured logs and safe error responses.
* Expose liveness when process health matters and readiness when traffic must wait for configuration, dependencies, migrations, or initialization.
* Handle termination signals: stop new work, allow in-flight work within the grace period when practical, then close pools and other long-lived resources.
* Outbound network calls MUST have explicit timeouts. Retry only safely repeatable failures, with bounded backoff.
* Define behavior for slow, unavailable, or invalid external dependencies; dependency failure must not silently corrupt local state.

**Reliability rule. Failure behavior is part of the feature. A design that explains only the success path is incomplete.**

## 8\. Testing and observability

Tests should prove the behavior and failure modes that matter. Coverage percentages do not replace risk-based test design.

| Risk | Primary evidence | Use when |
| :---- | :---- | :---- |
| **Business logic** | Unit test | Rules and edge cases are isolated |
| **Database behavior** | Real-database integration test | SQL, constraints, locks, transactions, or migrations matter |
| **HTTP / auth / errors** | API test | Validation, status, schema, authentication, or authorization matters |
| **Concurrency / one-time action** | Concurrent database-backed test | Races or duplicate effects are possible |
| **Critical release path** | Staging verification | Release-level behavior must be proven |

* Every production backend MUST automate important business rules. Database-dependent behavior MUST use a real compatible database when SQL, constraints, locks, migrations, or transactions are the risk.
* Protected endpoints MUST test authentication and authorization failures. Reproducible bugs SHOULD receive regression tests.
* Tier 3 backends MUST prove concurrency invariants that can threaten data integrity or event success and coordinate workload evidence with CQA / DevSecOps.
* Backend owns application telemetry; CQA / DevSecOps owns shared collection, retention, dashboards, and alerts.
* Tier 2 and Tier 3 SHOULD emit structured logs and the health, error, latency, and dependency signals required by the project tier.

**Testing rule. Do not mock away the behavior you need to prove.**

## 9\. Developer workflow and review

* README documents purpose, prerequisites, setup, common commands, and deeper docs. Keep .env.example complete and secret-free.
* Provide reproducible setup and consistent scripts for dev, build, typecheck, lint, tests, migrations, and the normal pre-merge check.
* Use consistent domain names, split modules by responsibility, and document non-obvious invariants, migrations, compatibility, and recovery decisions.

The Project Tech Lead is the normal qualified Backend reviewer under Code Contribution Guidelines V2.1.0. Senior Backend Engineers support specialist/high-risk review and architecture escalation.

Review focuses on correctness, contract, security, data integrity, reliability, evidence, and maintainability.

## 10\. Tier implications

CQA / DevSecOps V2.1.0 owns tier assignment, exceptions, and production release gates. Backend uses the same tiers only to determine application evidence.

| Tier | Backend application evidence |
| :---- | :---- |
| **Tier 1** | Core validation, safe configuration, basic tests, and migrations when stateful. |
| **Tier 2** | Full backend baseline, real-database integration, and critical flow proven in staging. |
| **Tier 3** | Tier 2 plus concurrency, load, retry, restart, or failure proof for high-risk invariants. |

## 11\. Backend definition of done and release evidence

### Feature complete

* Acceptance criteria are satisfied; external inputs are validated; authentication/authorization are correct where applicable.
* Database invariants and migrations are correct, important success/failure paths have automated evidence, and client-facing errors are safe.
* API documentation is updated when the contract changes.

### Release evidence

| Checkpoint | Backend provides | Shared owner |
| :---- | :---- | :---- |
| **Working branch → dev** | Relevant tests, validation, migrations, and contract changes. | Code Contribution review \+ CI |
| **dev → staging** | Production build, migration proof, configuration requirements, and readiness behavior. | CQA / DevSecOps |
| **Staging validation** | Critical flow, auth/data invariants, telemetry, and tier-required concurrency evidence. | Backend \+ CQA / DevSecOps |
| **staging → main → production** | Release-order, compatibility, and recovery assumptions. | CQA / DevSecOps |

**Boundary rule. Backend proves the application side. Production approval, secret delivery, deployment, backups, smoke assurance, and operational NO-GO decisions belong to CQA / DevSecOps V2.1.0.**

## 12\. Backend and CQA / DevSecOps boundary

| Owner | Responsibility |
| :---- | :---- |
| **Backend** | Application behavior and evidence: Dockerfile/runtime requirements, migrations, configuration/readiness semantics, graceful shutdown, and application telemetry. |
| **CQA / DevSecOps** | Shared delivery and operations: CI/CD, environments, production secrets, platform controls, release gates, backups, observability platforms, and recovery/rollback. |

## 13\. Handover and continuity

* Document system purpose, owners, repository, deployment target, architecture/data flow, and database/migration ownership.
* Document environment variable names and credential ownership without secret values; include health/readiness, logs, dashboards, alerts, backup/recovery expectations, and operational dependencies.
* Name owners for domains/DNS, identity providers, messaging/email, storage, third-party APIs, service accounts, and paid services required by the backend.
* Record known issues, technical debt, pending work, and release-order or compatibility constraints.

Record a short architecture decision when a choice is expensive to reverse or likely to confuse future maintainers.

## 14\. Advanced and AI-assisted work

* Caching, queues/workers, realtime transport, horizontal scaling, distributed tracing, advanced rate limiting, streaming, and distributed-system patterns are project-dependent. Add them only for a measured or well-defined need.
* Do not merge AI-generated code you cannot explain. Verify generated SQL, migrations, authentication/authorization logic, packages, APIs, commands, and security-sensitive code against authoritative documentation.
* Generated tests are not proof when they only repeat implementation assumptions. Do not send organization secrets or restricted data to unapproved AI services.

## Appendix A. Related LSCS standards

* [Code Contribution Guidelines V2.1.0](https://docs.google.com/document/d/1ckhnV-Mqh_zghVxJ3OksCIV5bKDhUbPwbpdwAcBBzqA/edit) \- issues, branches, pull requests, review routing, merge strategy, and dev → staging → main promotion mechanics.
* [CQA / DevSecOps Engineering Standard V2.1.0](https://docs.google.com/document/d/1uMosx9LT7S3ddSDm1XX9lFFqh2rHHdxPCFWuZkucb4U/edit) \- risk tiers, CI/CD controls, environments, secrets delivery, production release gates, operations, backup/recovery, and incidents.
* [Project Management & Technical Leadership Manual](https://docs.google.com/document/d/148I77WNqQcir5BcSKbCBXX-QF5-xwDQI_f7DjRuL9rs/edit) \- product/technical ownership, acceptance, validation, and project continuity.

This standard owns backend application behavior and application-side evidence. Reference the other standards for the processes they own.

## Appendix B. Implementation references

These sources explain how to implement a rule; they are not additional LSCS requirements.

| Backend concern | Primary implementation reference |
| :---- | :---- |
| **Supported runtime** | [Node.js releases / LTS](https://nodejs.org/en/about/previous-releases) |
| **Type safety** | [TypeScript TSConfig: strict](https://www.typescriptlang.org/tsconfig/strict) |
| **Fastify schemas** | [Fastify Validation and Serialization](https://fastify.dev/docs/latest/Reference/Validation-and-Serialization/) |
| **HTTP semantics** | [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) |
| **API description** | [OpenAPI Specification](https://spec.openapis.org/oas/) |
| **API error format** | [RFC 9457: Problem Details for HTTP APIs](https://www.rfc-editor.org/rfc/rfc9457.html) |
| **Application security** | [OWASP Application Security Verification Standard](https://owasp.org/projects/asvs/) |
| **Password storage** | [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) |
| **Database constraints / transactions** | [PostgreSQL official documentation](https://www.postgresql.org/docs/current/) |
| **Query analysis** | [PostgreSQL EXPLAIN documentation](https://www.postgresql.org/docs/current/using-explain.html) |
| **Connection pools** | [node-postgres Pool Sizing](https://node-postgres.com/guides/pool-sizing) |
| **Application logging** | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) |

## Appendix C. Governance

* Owner \- Vice President for Systems & Infrastructure. Technical maintainers \- Senior Backend Engineers and relevant Systems & Infrastructure leads.
* Review at least once per academic year and after a material incident exposes a backend standards gap.
* When a review issue repeats, prefer a test, lint rule, shared configuration, starter improvement, or authoritative reference over more prose.
