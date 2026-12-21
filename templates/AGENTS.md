<!--
Copy this file to the root of a project repository and replace every <placeholder>.
Delete lines that don't apply, then delete this comment. Keep the file short: agents read it every session.
If the repository already has an AGENTS.md, add these sections to it and keep what is there, such as the block Next.js generates.
For Claude Code, also add a CLAUDE.md containing one line: @AGENTS.md
Never put secrets or credentials in this file.
-->

# <Project name>

<One or two sentences: what it does and who uses it.>

- **Risk tier:** <1, 2 or 3, as confirmed by CQA / DevSecOps>
- **Project Manager:** <GitHub username> (owns scope, priorities and acceptance criteria)
- **Tech Lead:** <GitHub username> (reviews frontend and backend PRs)
- **Senior DevSecOps:** <GitHub username> (reviews CI/CD, infrastructure, deployment and security PRs)
- **Stack:** <for example, Next.js, Fastify, PostgreSQL>

## Commands

- Install: `<command>`
- Run locally: `<command>`
- Lint and typecheck: `<command>`
- Test: `<command>`
- Build: `<command>`
- Database migrations: `<command>`

## Where things are

- `<path>`: <what lives here>
- `<path>`: <what lives here>

## Which skill to use

- Writing stories or issues, starting work, branching, committing or opening a PR: load `lscs-contribute`
- Checking a change or reviewing a PR: load `lscs-review`
- Writing backend code: load `lscs-backend`
- Writing pages or components: load `lscs-frontend`
- Writing design issues or handoffs, or checking a build against its design: load `lscs-design-handoff`
- Promoting, deploying or preparing a launch: load `lscs-release`
- Turnover or documenting how the system is run: load `lscs-handover`

## Always

- The only permanent branches are `dev`, `staging` and `main`. Make a temporary branch from `dev` for each task and open a PR to `dev`. Never push directly to `dev`, `staging` or `main`.
- Never read `.env` files, even if asked. Use `.env.example` for variable names.
- Never print or share credentials, or student and member data.
- Contributors may use only the AI services in the LSCS approved list: <link to docs/approved-ai.md>
- Ask before pushing, opening a PR, adding a dependency, or running anything that deletes data.
- Say what you ran and what happened. Never claim a check passed without running it.
- Explain changes simply enough that the contributor can explain them to a reviewer.

## Project notes

- <A rule the code can't show, such as "registration must never exceed event capacity">
