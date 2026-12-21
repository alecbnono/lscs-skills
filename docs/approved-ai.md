# Approved AI services

> **Status: provisionally approved on December 20, 2026** by the LSCS skills project lead. It can be used now, and may change after review.
> Reviewed by: ____________ (suggested: VP for Systems & Infrastructure) Date: ____________
> Terms checked: December 20, 2026. Check again at the start of every term.

This list covers the rule in the Backend and CQA / DevSecOps standards against sending secrets or restricted data to unapproved AI services.

It covers LSCS code and internal information. Designers may still use other AI-assisted design tools, as the Product Design manual allows, but the "never send" list below applies to every tool.

We approve a **service and plan**, not just a company, because the same company can treat your data differently on each plan. Any model offered under an approved plan is fine, so this list doesn't change with every new model.

## Never send these to any AI, even an approved one

- `.env` files, passwords, API keys, tokens or private keys
- Member, student or applicant data, including names, ID numbers, emails and form responses
- Real database exports, or logs and screenshots that contain any of the above

Use made-up data instead. If you sent a secret by mistake, have it replaced and tell Senior DevSecOps.

## Approved for LSCS code

| Service and plan | Do this first |
|---|---|
| **ChatGPT and Codex**: Free, Plus, Pro | Turn **off** Settings → Data controls → "Improve the model for everyone" |
| **Claude and Claude Code**: Free, Pro, Max, Ultra | Turn **off** model improvement in Settings → Privacy |
| **Google Antigravity**: personal plans | Turn **off** Settings → Account → "Enable Telemetry" |
| **ChatGPT** Business, Enterprise or Edu; **Claude** Team or Enterprise; **Antigravity** through a Team plan | Nothing. Not used for training by default |
| **OpenAI API, Claude API, Gemini API with billing turned on** | Nothing. Not used for training by default |
| **OpenCode with OpenAI, Anthropic or Google models** through one of the APIs above or paid OpenCode Console credits | Nothing |
| **OpenCode free models** in the next table marked Approved | Use the LSCS `opencode.json` |

Don't send feedback, such as a thumbs up or down, on chats that contain LSCS code. Feedback can share the whole conversation, even with training turned off.

## OpenCode free models

| Model | What its provider does with your data | LSCS use |
|---|---|---|
| DeepSeek V4.1 Flash Free | Doesn't keep it or train on it | **Approved** |
| Hy4 Flash Free | Doesn't keep it or train on it | **Approved** |
| Muse Ember 1.1 Free | Doesn't train on it. Keeps it for 30 days. Some regions only | **Approved** |
| SubQ Savant 1.4 Free | Doesn't train on it. Keeps requests and may review them for misuse | **Approved** |
| Big Pickle, Iceman Free, Tidepool Alpha Free | Used to improve the model. The maker is not named | Not approved |
| Flint 1.1 Free | May be used to improve the model. Kept for 30 days | Not approved |
| Nemotron 3.5 Lightning Free, Nemotron 3.5 Super VL Free | Logged to improve NVIDIA products. Trial use only | Not approved |
| MiMo-V2.6-Flash Free, Jev 1.13 Free | Not clear enough. OpenCode says MiMo's free period is for collecting feedback | Not approved until clarified |

Free models come and go. **If a model isn't in this table, it isn't approved.** The `opencode.json` template blocks the ones marked not approved, but it can't block a model that appears later.

## Not approved

- **Gemini API without billing, and Google AI Studio for free.** Google uses what you send to improve its products, people may read it, and its terms say not to submit confidential or personal information.
- **The Gemini app on a personal account.** Google can still have people review chats with training turned off.
- **Any service not listed here.** Ask before using it with LSCS code or internal information.

You can use these to learn, with nothing from LSCS in the chat.

## Age limits

Claude and the Gemini API require users to be at least 18. OpenAI allows ages 13 to 17 with a parent or guardian's permission. Check the limits of any other service yourself. No one should need a service they are too young to use in order to contribute.

## Asking for a new service

Open an issue with the service, the plan, a link to its data policy, and answers to these questions:

1. Does it train on what we send? Can that be turned off?
2. How long does it keep our data, and can people read it?
3. Who makes it, and what does it cost?

## Sources

- OpenCode: [models and privacy](https://opencode.ai/docs/zen/)
- OpenAI: [how your data is used](https://help.openai.com/en/articles/5722486-how-your-data-is-used-to-improve-model-performance), [API data](https://developers.openai.com/api/docs/guides/your-data), [terms](https://openai.com/policies/row-terms-of-use/)
- Anthropic: [Claude Code data usage](https://code.claude.com/docs/en/data-usage), [model training](https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training), [terms](https://www.anthropic.com/legal/consumer-terms)
- Google: [Gemini API terms](https://ai.google.dev/gemini-api/terms), [Antigravity terms](https://antigravity.google/terms), [Antigravity settings](https://antigravity.google/docs/settings), [Gemini app privacy](https://support.google.com/gemini/answer/13594961)
