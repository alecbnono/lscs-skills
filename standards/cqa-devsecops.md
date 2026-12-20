<!-- Copied from https://animo.li/devsecops-manual (Google Doc 1uMosx9LT7S3ddSDm1XX9lFFqh2rHHdxPCFWuZkucb4U). Edit the Doc, not this file. -->

| La Salle Computer Society CQA / DevSecOps Engineering Standard *V2.1.0 \- October 2026 \- 41st LSCS* | ** |
| :---- | ----: |

---

**Continuous quality. Secure delivery. Reliable operations.**

This standard defines the minimum quality, delivery, security, and operational controls for LSCS-managed deployable systems and shared infrastructure. It applies from project setup through handover or retirement. Project-specific commands belong in runbooks, not here.

**CLASSIFY → PROVE → PROMOTE → VERIFY → OPERATE → RECOVER**

* Classify by real failure consequences, data sensitivity, traffic, concurrency, and operational impact.
* Automate repeatable checks; use human review for judgment, risk, and exceptions.
* Required CI, qualified review, and release checks must pass before production.
* Keep production secrets and privileged access out of Git, tickets, screenshots, and chat.
* Record the exact change/build being released and the proof used to approve it.
* Tier 3 systems must prove load, simultaneous-action, recovery, and event-readiness assumptions.

## Scope and requirement language

This standard applies to LSCS-managed deployable applications/services, internal operational systems, shared infrastructure, and production data stores. A prototype becomes production-controlled before real users or important organizational data depend on it.

MUST \= required. SHOULD \= the normal expectation unless a documented technical reason justifies a different approach. MAY \= optional.

**Equivalent approach rule. A different control is acceptable only when it preserves the same security, evidence, ownership, and recovery outcomes.**

# Part I. Foundation & quality

## 1\. Ownership and release authority

CQA / DevSecOps coordinates quality checks separate from implementation when practical, secure delivery, shared platform security, production readiness, operations, and recovery. Application engineers remain responsible for correct implementation.

* Product / Project \- acceptance criteria, priority, product risk, and business validation.
* Frontend / Backend \- implementation correctness, application tests, useful logs, and application security behavior.
* CQA / DevSecOps \- risk tiering, delivery checks, platform security, release gates, monitoring, backup/recovery, and incident readiness.
* Senior CQA / DevSecOps or VP Systems & Infrastructure \- Tier 3 confirmation, high-risk exceptions, shared-platform changes, launch decisions, and incident escalation.

**Release authority. CQA / DevSecOps may block production when a required quality, security, reliability, or readiness check has not been proven.**

## 2\. Project risk tiers

The project team and CQA / DevSecOps assign the initial tier during setup. Senior CQA / DevSecOps confirms Tier 3\. Reassess when users, data sensitivity, traffic, dependencies, money/one-time actions, or operational impact materially change.

Higher tiers require stronger proof, not different correctness standards.

| Tier | Typical use | Minimum proof |
| :---- | :---- | :---- |
| **Tier 1** | Low-risk internal utility or prototype | Repeatable checks, basic tests, safe secrets, deployment linked to a known change |
| **Tier 2** | Normal production system for students/officers/organization | Tier 1 \+ integration/database-change tests, protected staging/production path, monitoring, backup/recovery if stateful |
| **Tier 3** | Event-critical, sensitive, high-traffic, money/one-time-action, or capacity-sensitive | Tier 2 \+ realistic load/concurrency tests, restore proof, event monitoring, incident lead, launch approval |

## 3\. Quality planning and test strategy

For Tier 2 and Tier 3, identify the critical user/staff flows, access-control rules, data rules that must never break, expected traffic, important dependencies, and release blockers before release work is complete.

Use the simplest test that can reliably prove the behavior:

* Pure logic or one component \- unit/component test or a small integration test.
* Database rules, migrations, access control, transactions, or external API behavior \- integration test using the real dependency.
* Critical user flow \- end-to-end test or focused smoke test.
* Known or previously observed failure \- regression or exploratory test.
* Shared data, one-time actions, event spikes, or capacity limits \- simultaneous-action or load test.

### Test integrity

* Use real platform/database behavior when transactions, locking, schema, or dependency behavior is the risk.
* Use predictable isolated test data; never copy production personal data or secrets into test or CI.
* Fix unreliable required checks or temporarily isolate them with a named owner. Do not accept rerun-until-green.

## 4\. Severity and exceptions

* P0 \- catastrophic security compromise, destructive data loss, or critical-event/system failure. Release blocked.
* P1 \- serious security, data-integrity, availability, or recovery risk. Exception requires Senior CQA / DevSecOps and VP Systems & Infrastructure approval.
* P2 \- significant but limited-scope risk or engineering deviation. Relevant Senior Engineer may approve.
* P3 \- low-impact convention or documentation issue. Normal project or Senior review.

Record every exception with the risk, reason, owner, temporary safeguard, approver, and review or expiry date. Temporary exceptions must not silently become permanent.

# Part II. Secure delivery & platform

## 5\. LSCS tooling and conventions

These are the current LSCS defaults. Tools may change; the required security, evidence, ownership, and recovery outcomes do not.

| Need | LSCS default | Use |
| :---- | :---- | :---- |
| **Source control / PRs** | GitHub | All LSCS-managed repositories |
| **CI** | GitHub Actions | Every deployable repository |
| **Containers** | Docker / Docker Compose | Containerized services |
| **Deployment / routing** | Dokploy \+ Traefik | Staging and production hosting/routing |
| **DNS / edge** | Cloudflare | Public DNS, edge controls, applicable rate limiting |
| **Secrets** | Bitwarden | Production and service credentials |
| **Monitoring** | SigNoz \+ OpenTelemetry | Tier 2/3 production systems |
| **Load testing** | k6 or approved project load script | Tier 3 or explicit capacity/concurrency risk |
| **Database** | Project-selected | Use the real engine for database-dependent tests |

### Core conventions

* Contribution and branch promotion follow [Code Contribution Guidelines V2.1.0](https://docs.google.com/document/d/1ckhnV-Mqh_zghVxJ3OksCIV5bKDhUbPwbpdwAcBBzqA/edit?usp=drivesdk): working branch → dev → staging → main.
* dev is shared integration, staging is the release-candidate source for the staging environment, and main is the production source.
* Development/staging/production configuration and credentials are separated. Test or mock authentication, destructive reset controls, and debug bypasses must not remain enabled in production.
* Production source and infrastructure configuration live in approved LSCS repositories.
* Shared hosting, DNS, databases, organization-level accounts, and privileged production access are coordinated through Systems & Infrastructure. Do not create unmanaged production resources.

## 6\. Repository, CI, and promotions

[Code Contribution Guidelines V2.1.0](https://docs.google.com/document/d/1ckhnV-Mqh_zghVxJ3OksCIV5bKDhUbPwbpdwAcBBzqA/edit?usp=drivesdk) owns branch and merge mechanics. This standard defines the checks that must pass around them.

* Working branch → dev \- run required CI on the current pull request/merge candidate and obtain qualified review.
* dev → staging \- verify the integrated candidate, required migration/build checks, and successful staging deployment.
* staging → main \- require the release gates in Part III for the exact candidate being promoted.
* main → production \- deploy through the approved delivery path, then run readiness and critical smoke checks.

### Minimum CI by tier

* Tier 1 \- repeatable install, relevant style/type checks, automated tests, and build.
* Tier 2 \- Tier 1 plus integration/database-change checks, dependency and secret scans, and production image build when containerized.
* Tier 3 \- Tier 2 plus real-database verification, critical end-to-end tests, relevant simultaneous-action tests, load evidence, and explicit release approval.

Required checks that repeatedly create false or ignored warnings must be tuned, fixed, replaced, or removed.

## 7\. Dependencies, builds, and release evidence

* Use secret scans, dependency/container vulnerability scans, and code-analysis checks where they meaningfully reduce risk.
* Fix exploitable Critical findings or protect them with a verified mitigation before production. High findings require a fix, mitigation, or documented risk acceptance.
* Commit lockfiles, use repeatable installs, review new dependencies and GitHub Actions, and pin security-sensitive Actions to an exact reviewed commit when practical.
* Keep container images minimal, exclude secrets/unneeded files, and run without root privileges unless documented otherwise.
* When practical, promote the same verified artifact through later environments; otherwise keep each build traceable to its exact source revision.
* Record the exact source commit and deployed build/image. Do not claim signing, provenance, or other supply-chain maturity without evidence.

Evidence rule. Required proof must be reviewable by another officer and tied to the relevant change, release, or environment. Store it in the PR/CI run, issue or release record, project release-evidence document, runbook, or monitoring system as appropriate. Screenshots may support evidence but should not replace machine-verifiable results when those exist.

A release record should identify at least the commit/build, target environment, required check/result, timestamp, owner, and any approved exception.

**Code-ready is not production-ready. Passing build/tests proves the candidate; production readiness also includes deployed configuration, data, dependencies, access, monitoring, and recovery.**

## 8\. Environments, secrets, and privileged access

* Production secret values MUST NOT appear in Git, tickets, screenshots, chat, or handover documents.
* Store LSCS production/service secrets in Bitwarden or another approved secret store.
* Give each person or service only the access it needs; use individual accounts, MFA, and scoped service credentials.
* Review access during onboarding, role changes, and offboarding; remove access when its purpose ends.
* Every production secret needs a named owner and a clear revocation/replacement path; rotate or revoke exposed credentials.
* Where the database supports it, normal application runtime credentials should not also be schema-owner/admin credentials. Keep migration/provisioning access controlled.
* Shared infrastructure, organization-wide repository/access rules, and shared secret-management changes SHOULD receive Senior or VP review.

## 9\. Hosts, edge, data, and scaling

* Expose only required network services. Prefer key-based SSH; disable direct root/password SSH unless a documented recovery need exists; remove stale keys.
* Keep hosts and critical packages supported and updated; monitor disk, CPU, memory, and container restarts.
* Keep production databases private unless a reviewed requirement justifies controlled external access.
* Use HTTPS. Configure trusted proxies/client-IP handling intentionally; if the app trusts Cloudflare or forwarded headers, prevent arbitrary direct-origin clients from spoofing that trust.
* Use WAF/rate limiting when justified; neither replaces application authorization.
* Process-local sessions, locks, queues, rate limits, or realtime/SSE state are not automatically safe across replicas. Use shared state or remain explicitly single-instance until scaling is proven safe.
* Set CPU/memory limits from measured behavior and host capacity, not copied defaults.

Privacy. Handle personal data under the Philippine Data Privacy Act and applicable LSCS controls. Do not log secrets or sensitive personal data without an approved operational need.

# Part III. Reliability, release & continuity

## 10\. Health, observability, and readiness

Liveness asks whether the process is running. Readiness asks whether the service is safe to receive real traffic. For Tier 2 and Tier 3, deployment completion should depend on readiness, not only on a running container.

* Tier 2 and Tier 3 SHOULD expose searchable logs, request counts, error rates, response-time metrics, resource health, and meaningful service health checks.
* Where practical, telemetry should identify the release and request involved so failures can be traced.
* Every alert needs an owner, severity, and expected action. If nobody knows what to do when it fires, it is noise.
* After deployment, verify readiness, run a focused critical-flow smoke test, and watch errors/resources for unexpected changes.

## 11\. Backup and recovery

* Tier 2 and Tier 3 systems that store important data MUST define backup method, retention, owner, and restore procedure.
* Protect sensitive backups, make backup failures visible, and avoid relying on the same failure domain as the only useful copy of primary data.
* Set recovery-point and recovery-time targets (RPO/RTO) from project impact, not arbitrary enterprise numbers.
* Test restoration into an isolated destination and verify important data and application rules, not only that the file restored.
* Tier 3 SHOULD rehearse recovery before a high-risk launch.

**Recovery rule. A backup is only useful when restoration has been proven.**

## 12\. Incident response and operational guides

**DETECT → TRIAGE → CONTAIN → RECOVER → VERIFY → COMMUNICATE → LEARN**

* Name one incident lead for major production incidents or critical events.
* Protect users and data first; contain the problem and restore safe service rather than preserving a bad release.
* Record the timeline, affected systems, decisions, and recovery actions. Revoke/replace credentials when compromise is credible.
* Verify system and data state before reopening critical operations.
* For P0/P1 or recurring incidents, write a short blameless review with impact, cause, recovery, prevention actions, owners, and follow-up.

Production documentation should identify the owner, repository, deployment target, major dependencies, where secrets are stored (without values), data/backup location, monitoring/logs/alerts, and recovery path.

Maintain step-by-step guides for deployment/rollback, restore, secret revocation/replacement, access changes, server/deployment recovery, credential leaks, and failed database changes.

## 13\. Release workflow and gates

[Code Contribution Guidelines V2.1.0](https://docs.google.com/document/d/1ckhnV-Mqh_zghVxJ3OksCIV5bKDhUbPwbpdwAcBBzqA/edit?usp=drivesdk) owns the branch mechanics. CQA / DevSecOps owns the release evidence and operational gates around those promotions.

| Checkpoint | Required outcome | Typical proof |
| :---- | :---- | :---- |
| **Working branch → dev** | Contribution CI passes and qualified review is complete | PR \+ current CI run |
| **dev → staging** | Integrated candidate is known; build/migration checks pass; staging deploy succeeds | Promotion PR \+ staging deploy record |
| **Staging validation** | Critical flow, security/data rules, monitoring, and tier-required tests pass | Test results \+ acceptance/release record |
| **staging → main** | No release blocker remains; exact release candidate and recovery path are known | Approved promotion PR \+ commit/build \+ recovery plan |
| **Production deploy** | Readiness and smoke checks pass; monitoring shows no unexpected failure | Deploy record \+ health/smoke result \+ dashboard/logs |

**NO-GO. If a required release check fails or has no reviewable proof, do not release.**

## 14\. Tier 3 and event-critical readiness

* Test expected peak traffic and important simultaneous actions against defined pass limits. Watch latency/errors with CPU, memory, database connections, queueing, and load-generator health.
* Prove critical one-time or simultaneous actions safe against duplicates, lost updates, capacity violations, and blind retries.
* Restore a backup successfully and understand the recovery targets.
* Rehearse the real operator workflow on representative devices and the expected venue/network when those are part of the system.
* Name the incident lead, primary and backup infrastructure/operator contacts, escalation path, and behavior when a critical external dependency fails.
* The original developer must not be the only person able to deploy, pause, inspect state, roll back, or recover credentials.
* Record required Senior / VP launch approval and define an appropriate post-launch monitoring period.

## 15\. AI, handover, retirement, and governance

### AI-assisted work

* Do not execute privileged AI-generated commands or configuration you do not understand.
* Review AI-generated tests, Dockerfiles, CI workflows, firewall rules, and infrastructure like human-authored changes.
* Do not place production credentials or restricted organizational data into AI services that are not approved for them.

### Handover

* The next term must be able to operate the system without one officer's memory.
* Document ownership, administrator access, branch/environment mapping, credential replacement/revocation, CI/CD, monitoring, backup/restore, incidents, known risks, and stale-access removal.
* Keep at least one independent backup operator for critical production systems where practical.

### Retirement

* Archive required source, documentation, and release/incident evidence.
* Decide approved data retention/deletion and remove unused deployments, DNS records, secrets, service accounts, and privileged access.
* Update the infrastructure inventory and stop unnecessary hosting/billing.

### Governance

* Owner \- Vice President for Systems & Infrastructure; maintainers \- Senior CQA / DevSecOps Engineers and relevant Technology Division leads.
* Review at least annually and after a material incident or recurring control failure.
* If the same issue keeps recurring, solve it with templates, platform defaults, automation, runbooks, or authoritative links before adding more prose.
* Do not add Kubernetes, service meshes, multi-region architecture, formal 24/7 on-call, or similar complexity without a real requirement.

Update this standard when LSCS risk, incidents, platform capability, or workflow changes \- not because a tool is fashionable.

# Part IV. Checklists & references

## Appendix A. Practical DevSecOps lifecycle checklist

| Stage | Check |
| :---- | :---- |
| **Project setup** | Tier assigned; owners named; repo/access/branch protections/CI baseline ready; environment and secrets plan exists. |
| **Working branch → dev** | Required CI passes; no leaked secrets; relevant tests pass; qualified reviewer approves. |
| **dev → staging** | Integrated candidate identified; staging config/secrets are correct; migrations/build checks pass; staging deploy succeeds. |
| **Staging validation** | Critical flow works; authorization/data rules hold; logs/health work; tier-required load/concurrency checks pass. |
| **staging → main** | Product/technical validation complete; release gates pass; exact commit/build and recovery plan are recorded. |
| **Production deploy** | Readiness passes; critical smoke passes; monitoring is healthy; no unexpected error/resource spike. |
| **Operate / incident** | Named owner watches the system; incident path works; decisions and recovery actions are recorded. |
| **Handover / retire** | Access reviewed; credentials transferred/revoked; recovery documented; obsolete resources removed. |

## Appendix B. Senior review quick card

* Risk & evidence \- What can fail, what will users notice, and is the proof strong enough for the risk?
* Security \- Can the wrong user or untrusted code reach data, secrets, or production?
* Build & data \- What exact build/image is being released, and are database changes, transactions, and recovery safe?
* Performance \- What happens at peak traffic and when important actions happen at the same time?
* Operations & recovery \- Will operators detect failure, and can another officer restore service/data?
* Handover \- Can the next term operate it without private knowledge?

## Appendix C. Related LSCS standards

* [Code Contribution Guidelines V2.1.0](https://docs.google.com/document/d/1ckhnV-Mqh_zghVxJ3OksCIV5bKDhUbPwbpdwAcBBzqA/edit?usp=drivesdk) \- issues, working branches, PRs, reviews, branch protection, and dev → staging → main promotion mechanics.
* [Project Management & Technical Leadership Manual](https://docs.google.com/document/d/148I77WNqQcir5BcSKbCBXX-QF5-xwDQI_f7DjRuL9rs/edit?usp=sharing) \- PM/Tech Lead authority, User Stories, validation, Definition of Done, and continuity.
* Backend Engineering Standard \- application behavior, APIs, validation, data integrity, implementation testing, and server lifecycle.

Boundary. This standard owns quality assurance, secure delivery, shared-platform controls, production readiness, operations, and recovery. Use the other standards for their own domains instead of repeating them here.

## Appendix D. Implementation references

These sources explain how to implement a control; they are not extra LSCS requirements. Keep a source only when an officer can point to the LSCS control it supports.

| LSCS control | Primary implementation reference |
| :---- | :---- |
| **Secure development / app assurance** | [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final); [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) |
| **Repository / CI security** | [GitHub Secure Use](https://docs.github.com/en/actions/reference/security/secure-use); [GitHub Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets); [OWASP CI/CD Security](https://owasp.org/www-project-top-10-ci-cd-security-risks/) |
| **Container builds / resource limits** | [Docker Build Best Practices](https://docs.docker.com/build/building/best-practices/); [Docker Resource Constraints](https://docs.docker.com/engine/containers/resource_constraints/) |
| **Deployment platform** | [Dokploy documentation](https://docs.dokploy.com/) |
| **Edge, client IP, rate limiting** | [Cloudflare HTTP headers / original visitor IP](https://developers.cloudflare.com/fundamentals/reference/http-request-headers/); [Cloudflare Rate Limiting](https://developers.cloudflare.com/waf/rate-limiting-rules/) |
| **Secrets** | [Bitwarden Secrets Manager](https://bitwarden.com/help/secrets-manager/); [OWASP Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) |
| **Privacy** | [National Privacy Commission \- Data Privacy Act](https://privacy.gov.ph/data-privacy-act/) |
| **Telemetry** | [OpenTelemetry](https://opentelemetry.io/docs/); [SigNoz](https://signoz.io/docs/) |
| **Load testing** | [Grafana k6](https://grafana.com/docs/k6/latest/) |
| **Backup / restore** | Official documentation for the database in use |
| **Incident response** | [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) |

**Reference rule. Use official technical documentation for implementation details instead of turning this manual into a tool tutorial.**
