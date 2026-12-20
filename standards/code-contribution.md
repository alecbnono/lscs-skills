<!-- Copied from https://animo.li/tech-contribution-guidelines (Google Doc 1ckhnV-Mqh_zghVxJ3OksCIV5bKDhUbPwbpdwAcBBzqA). Edit the Doc, not this file. -->

| La Salle Computer Society Code Contribution Guidelines *V2.1.0 \- October 2026 \- 41st LSCS* |  |
| :---- | ----: |

**Small changes. Clear intent. Automated checks. Qualified review.**

This standard defines the minimum contribution workflow for LSCS Technology Division repositories. It is a reference for day-to-day work, not a Git textbook.

## Quick Start

Use this first. Read the deeper sections only when they become relevant to your work.

**ISSUE → WORKING BRANCH → SELF-REVIEW → PR TO DEV → CI → QUALIFIED REVIEW → DEV → STAGING → MAIN → PRODUCTION**

* Start significant work from a tracked issue with a clear outcome.
* Keep each change focused enough to review, test, and revert safely.
* Review your own diff and run the relevant checks before requesting review.
* Required CI and qualified review must pass before merge or promotion.
* Never commit secrets or restricted production data.
* Use the smallest safe path for urgent fixes, then document any bypass.

**

## 1\. How to use this standard

Use this standard for day-to-day contribution decisions across LSCS Technology Division repositories. It covers issues, branches, pull requests, review, automated checks, and branch promotion.

Commands, tool setup, and project-specific deployment steps belong in project runbooks or official documentation.

## 2\. Requirement language

* MUST \- required for every applicable contribution.
* SHOULD \- the expected default unless a documented technical reason justifies a different approach.
* MAY \- optional and project-dependent.

**Flexibility rule. A team may use an equivalent workflow only if it preserves the same review, evidence, security, and ownership outcomes.**

## 3\. Responsibility boundaries

* Product Manager \- owns requirements, priority, acceptance criteria, scope, and product validation.
* Project Tech Lead \- coordinates application architecture, feasibility, technical risks, implementation direction, and Frontend/Backend technical review.
* Contributor \- implements the assigned work, tests it, self-reviews it, and provides enough proof for independent review.
* Product Design \- validates design accuracy and user-facing behavior where applicable.
* Senior DevSecOps \- owns repository and delivery baselines and reviews DevSecOps-facing changes.
* Relevant Senior Engineers or VPs \- support high-risk or specialist decisions when the normal reviewer needs escalation.

## 4\. Core rules

* Automation checks repeatable facts. Human review checks judgment, risk, and maintainability.
* Risk determines review depth. Do not add process that does not solve a real project risk.
* A green pipeline is proof that checks passed, not permission to ignore a known defect or failed requirement.
* Merged, staging-validated, and release-ready are different states.
* AI may help with implementation, but the contributor remains responsible for understanding, testing, and explaining the submitted change.

# Part II. Work, pull requests & review

## 5\. Issues and scope

Changes that affect behavior, data, security, deployment, or tracked project requirements SHOULD begin from a tracked issue. Minor typo or documentation-only cleanup MAY use only a pull request.

* State the problem or expected behavior.
* Use observable acceptance criteria.
* Call out important dependencies, assumptions, or risks.
* Identify the relevant domain or owner.

Product Managers own User Stories and product acceptance criteria. The Product Manager and Tech Lead refine stories together and create domain-specific implementation issues only when needed.

A contribution SHOULD represent one coherent change. Split unrelated work or work that can be reviewed and reverted independently. Do not use a fixed line-count limit.

## 6\. LSCS branch promotion workflow

The default LSCS workflow is working branch → dev → staging → main.

| Branch | Purpose | Normal input | Environment |
| :---- | :---- | :---- | :---- |
| **dev** | Shared integration | Working-branch PRs | Optional development/integration environment |
| **staging** | Release candidate | Promotion PR from dev | Staging environment |
| **main** | Production source | Promotion PR from staging; approved hotfix | Production environment |

* Normal feature, fix, refactor, documentation, and test work targets dev through a pull request.
* Promote dev to staging through a promotion pull request when the integrated candidate is ready for staging validation.
* Promote staging to main only after the release candidate passes the required product, technical, and DevSecOps checks.
* Do not develop features directly on staging or main. If staging validation finds a defect, fix it on a working branch targeting dev, then promote the corrected candidate again.
* Keep working branches short-lived. Avoid late integration and long-running feature branches.

**

## 7\. Branch naming and commits

Use short descriptive branch names tied to an issue when one exists.

`feature/42-google-auth`

`fix/57-expired-session`

`refactor/61-auth-service`

`docs/70-deployment-guide`

`hotfix/92-login-outage`

Meaningful commit and squash-merge titles SHOULD follow Conventional Commits: \<type\>\[optional scope\]: \<description\>. Common types include feat, fix, docs, refactor, test, ci, and chore.

A breaking change MUST be identified in the pull request and final merge commit or squash commit. Include migration or compatibility notes when needed.

## 8\. Pull request minimums

Open a pull request when one coherent change is ready for automated checks or useful human review. Open a Draft PR earlier when architecture, API, database, security, or cross-domain feedback would prevent rework.

A pull request SHOULD have one primary purpose and enough context for a reviewer to understand what changed, why it changed, and what behavior is affected.

* Summary and linked issue.
* How the change was verified.
* Risk or impact.
* Deployment or migration notes when applicable.

## 9\. Author self-review and proof

Before requesting review, the author SHOULD:

* Read the full diff and remove debug output, dead code, temporary bypasses, and accidental files.
* Run the relevant tests, build, type checks, lint, or project checks.
* Confirm no secrets or restricted data were committed.
* Check that acceptance criteria are satisfied and relevant documentation is updated.
* Explain known limitations or unresolved risks.

Proof should match the risk of the change. Use passing tests, integration or end-to-end results, manual steps, screenshots, migration checks, or security/concurrency evidence when relevant. Link or summarize only what helps the reviewer decide.

**Author rule. Do not spend another engineer's review time on defects you would have found by reading your own diff or running the documented checks.**

## 10\. Review ownership

* Frontend and Backend PRs \- Project Tech Lead is the primary qualified technical reviewer.
* DevSecOps-facing PRs \- Senior DevSecOps is the primary qualified reviewer.
* Design or interaction changes \- Product Design validates design accuracy after technical review where applicable.
* Product acceptance \- Product Manager validates acceptance criteria after the implementation is technically complete.
* High-risk or specialist changes \- escalate to the relevant Senior Engineer, VP, or Technology Division leadership when the normal reviewer lacks enough expertise.

**

## 11\. Review decisions

Review is an independent engineering check. Focus on correctness, security, proof, maintainability, compatibility, operations, and scope.

Use these labels when they help:

* BLOCKING \- must be resolved before merge.
* QUESTION \- clarification is needed before confident review.
* SUGGESTION \- recommended improvement that is not merge-blocking.
* NIT \- minor readability, style, or polish feedback.

Involve the right specialist for authentication, authorization, destructive migrations, transaction or concurrency behavior, secrets, privileged workflows, infrastructure, production access, privacy-sensitive processing, destructive operations, or major architecture changes.

**Review rule. Approval follows expertise and risk, not title alone. One qualified approval is normally enough unless the change genuinely needs specialist review.**

# Part III. CI, promotion & secure contribution

## 12\. Required automated checks

Every deployable LSCS repository MUST have CI appropriate to the project. The CQA / DevSecOps Engineering Standard owns the detailed controls; this manual defines when contribution checks must pass.

* Before merge to dev \- run the required checks on the current pull request commit or merge candidate.
* Before dev → staging \- run the checks needed to prove that the integrated candidate is ready for staging validation.
* Before staging → main \- run the required release-facing checks for the exact candidate being promoted.

Where applicable, normal application CI SHOULD cover repeatable dependency installation, lint or formatting, type checks, unit tests, relevant integration tests, security checks, and a production build.

Fix, replace, or remove flaky and meaningless required checks.

## 13\. Protected branches

dev, staging, and main MUST be protected according to project needs. At minimum, require pull requests, relevant status checks, qualified approval, and resolution of blocking review conversations. Block ordinary direct pushes and force pushes.

main should have the strongest protection because it is the production branch. Detailed rulesets, bypass access, CODEOWNERS, merge queues, environment protection, and deployment controls belong in the CQA / DevSecOps Engineering Standard.

## 14\. Merge and promotion rules

* Working branch → dev. Squash and Merge is the default for working-branch PRs unless the project has a documented reason to preserve individual commits.
* dev → staging and staging → main. Use promotion pull requests with merge commits so the promoted history is preserved. Do not squash promotion PRs.
* Merge-ready means a change is safe to integrate into its target branch.
* Staging-ready means the integrated dev candidate is ready for staging deployment and validation.
* Release-ready means the staging candidate has passed the required product, technical, and DevSecOps checks.

Production deployment should originate from reviewed main code and an identifiable commit or build. Merge permission and production deployment permission are separate concerns.

## 15\. Hotfixes and emergency changes

**PRODUCTION ISSUE → HOTFIX BRANCH → PR TO MAIN → CRITICAL CI → QUALIFIED REVIEW → DEPLOY → SYNC FIX BACK TO STAGING AND DEV**

Emergency does not mean direct-to-production by default. If an emergency bypass ("break-glass") is required, limit it, record what was bypassed and why, review the final change afterward, and create follow-up work when needed. After production is fixed, propagate the same fix back to staging and dev through reviewed synchronization changes.

**

## 16\. Secure and responsible contribution

* Never commit passwords, API secrets, private keys, access tokens, database credentials, production environment contents, or restricted student/member data.
* If a credential reaches Git history, treat it as compromised and rotate it. Deleting the line is not enough.
* Make dependency changes intentionally and verify them.
* For material database migrations, document compatibility, deployment order, test proof, and recovery steps.
* Changes to privileged CI/CD workflows require Senior DevSecOps review. GitHub Actions and equivalent workflows MUST use least-privilege permissions and MUST NOT expose production secrets to untrusted pull-request contexts.
* AI may help with implementation, but the contributor must understand, review, test, and be able to explain every submitted change.

## 17\. Handover and governance

Senior DevSecOps owns repository initialization, branch/ruleset configuration, the CI/CD baseline, environment strategy, and deployment controls under the CQA / DevSecOps Engineering Standard.

Before turnover, document repository owners, review routing, required checks, the branch promotion workflow, release/deployment ownership, known exceptions, unresolved technical debt, and service or bot ownership without exposing secret values.

Prefer team or role ownership over personal student accounts when practical.

Owner \- Vice President for Systems & Infrastructure. Maintainers \- relevant Senior Engineers and CQA / DevSecOps maintainers.

**Change rule. Update this standard because a real LSCS problem, risk, or workflow changed, not because a new tool or trend appeared.**

# Appendix A. Pull request template

`## Summary`

`What changed and why?`

`## Linked Issue`

`Closes #`

`## Verification`

`- Automated checks / CI`

`- Manual verification, if relevant`

`- Other proof or N/A with reason`

`## Risk / Impact`

`What could this affect?`

`## Deployment / Migration Notes`

`Only when applicable.`

`## Notes for Reviewers`

`Call out anything that deserves particular attention.`

# Appendix B. Issue minimums

### Feature or domain issue

* Problem or expected behavior.
* Observable acceptance criteria.
* Dependencies, assumptions, or risks.
* Relevant domain or owner.

### Bug report

* Impact or severity.
* Expected versus actual behavior.
* Steps to reproduce when reproducible.
* Environment/context and useful proof.

# Appendix C. Reviewer quick card

* Correctness \- does it satisfy the requirement and important edge cases?
* Security \- are permissions, inputs, secrets, dependencies, and sensitive data safe?
* Proof \- do tests or verification prove the risky behavior?
* Maintainability \- can another LSCS engineer understand and safely modify this next term?
* Compatibility \- could this break APIs, schemas, clients, deployments, or migrations?
* Operations \- if relevant, can we deploy, monitor, debug, and recover?

# Appendix D. Related LSCS standards

* Project Management & Technical Leadership Manual \- PM/Tech Lead authority, User Story ownership, issue decomposition, validation, and Definition of Done.
* CQA / DevSecOps Engineering Standard \- repository governance, CI/CD, environments, secure delivery, release readiness, operations, and recovery.
* Backend Engineering Standard \- backend architecture, APIs, validation, data integrity, implementation testing, and server lifecycle behavior.
*

# Appendix E. External references

References used by this standard:

* [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) \- commit and merge-title format.
* [Google Engineering Practices: Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html) \- small, reviewable changes.
* [GitHub Docs: Protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) \- branch protection behavior.
* [GitHub Docs: CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) \- review routing and ownership.
* [GitHub Docs: Secure use reference for GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) \- workflow permissions and secret safety.

**Reference rule. Use external sources for full specifications. Keep this manual focused on LSCS contribution rules and decisions.**
