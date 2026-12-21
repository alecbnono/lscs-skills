# Using AI on LSCS projects

You can use AI to plan, write, test and review code. You don't have to, and you don't need a paid plan. **You own what you submit:** if you can't explain it to a reviewer, it isn't ready.

## Never share with AI

- `.env` files, passwords, API keys or tokens
- Anyone's personal data: names, ID numbers, emails, form responses
- Real database exports, or logs and screenshots that contain any of these

Use made-up data. If you share a secret by mistake, tell your Tech Lead and Senior DevSecOps right away so it can be replaced. Deleting the chat is not enough.

## Set up once

Pick one tool from the [approved list](approved-ai.md).

**OpenCode (free)**

1. Install it. On macOS or Linux, run `curl -fsSL https://opencode.ai/v2/install | bash`. On Windows, download the app from [opencode.ai/docs](https://opencode.ai/docs/).
2. Open a terminal in your project's folder and run `opencode`.
3. Type `/models` and choose a free model from the approved list. The free models work without an account.

**ChatGPT or Codex, Claude or Claude Code, Antigravity**

Turn off model training **before** your first LSCS chat:

| Service | Setting |
|---|---|
| ChatGPT, Codex | Settings → Data controls → turn off "Improve the model for everyone" |
| Claude, Claude Code | [Privacy settings](https://claude.ai/settings/data-privacy-controls) → turn off model improvement |
| Antigravity | Settings → Account → turn off "Enable Telemetry" |

## Your first task

Open the AI tool **inside the project's folder**, so it can find the project's rules (`AGENTS.md`) and the LSCS skills. If the project has no `AGENTS.md`, ask your Tech Lead.

1. **Understand.** "Read issue 42 and the code it affects. Explain what needs to change. Don't edit anything yet."
2. **Plan.** "Give me a short plan, and tell me what you're unsure about."
3. **Build one small part.** "Do step 1 only, and follow the LSCS skills."
4. **Check.** Read every changed line and run the app yourself. Then ask: "Review my changes using lscs-review."
5. **Submit.** "Prepare a PR using lscs-contribute." Read the text before you say yes to publishing it.

## Don't trust it blindly

- AI can invent functions, packages and test results. Check the official docs before you install anything it suggests.
- Ask "How do you know?" and "Show me the line."
- Don't run a command you don't understand, especially one that deletes, resets or force-pushes.
- Get a person's help with sign-in, permissions, payments, database changes and personal data.

## When the free quota runs out

- Keep going without AI, or switch to another approved service. Don't use an unapproved model or share accounts.
- To make the quota last, give the AI one small task at a time, name the exact files, and start a new chat for each task.

## Getting help

Ask your Tech Lead. If a skill gives bad advice, open an issue in this repository with what you asked, what it did, and what you expected.
