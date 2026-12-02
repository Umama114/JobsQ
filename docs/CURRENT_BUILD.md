# JobsQ: what is built today

Status: 2 December 2026. This is the one page that says what the code actually does. Other documents describe the V1 target; where they go further than this page, that part is **planned, not built**. Where an older document disagrees, this page is right. How to run it: [../README.md](../README.md).

## 1. Decisions in force

| Topic | Now |
|---|---|
| Plans | **JobsQ AI** (`jobsq_ai`): JobsQ pays for the AI. **Your own AI** (`own_ai`, cheaper): the agents run on the user's Claude Code or Codex through the **JobsQ Connector**. Nobody enters an AI key. Prices open |
| Resume | Uploaded on the sign-up page, read without AI to fill the form, saved with the account **before payment**; the AI reads it when the plan starts |
| Order of work | Find jobs → pick → resume tailored → **Find referrals** (beside **Open the job**) → LinkedIn messages and email → apply → **I've applied** → **I've been shortlisted** → interview prep |
| Referrals | People the user already knows (LinkedIn `Connections.csv`) first, then people found by web search. **No AI.** One search per job; one email per job |
| WhatsApp | Optional, only with an active plan |
| Interview prep | Built, planned to be left out of V1 |

**Before charging for "Your own AI":** get written approval from Anthropic and OpenAI (their terms restrict using subscription logins in other companies' products).

## 2. What works

| Area | Built |
|---|---|
| Accounts | Register (one account per email and phone), email confirmation (dev inbox page; no real email yet), sign-in with lockout, password reset |
| Plans and access | Test-mode activation; access worked out from dates on every request: `full`, `limited`, `suspended` |
| Resume | PDF or Word, self-filling form, AI reading into a profile |
| Agents | Scout, Referrals, Resume tailor, LinkedIn, Email, Interview prep, and an assistant: [agents/](agents/README.md) |
| Web app | Start, Scout (job list), Applications (by stage), a thread per job with a **Next step** button, notes, Settings, light and dark mode, phone layout |
| WhatsApp | Meta test number: link by code, `find jobs`, `go 1,3`, `A1 referrals`, `A1 linkedin`, `A1 email`, `A1 shortlisted`, `A1 applied`, `jobs`, `status`, `help`, `stop`/`start`; the resume PDF is sent as a file |
| Connector | `connector/jobsq-connector.mjs`: outgoing requests only, empty folder, 2 jobs at a time |

Statuses: To apply, Applied, Interviewing, Offer, Rejected, Archived.

## 3. Services used

| For | Service | Setting in `.env` |
|---|---|---|
| Jobs | JSearch, SerpApi (Google Jobs) | `JSEARCH_RAPIDAPI_KEY`, `SERPAPI_KEY` |
| People and websites | Serper (default), Firecrawl, SerpApi | `SERPER_KEY`, `FIRECRAWL_KEY`, `SEARCH_PROVIDER` |
| Emails | Hunter (default) or Enrich.so | `HUNTER_API_KEY`, `ENRICH_KEY`, `EMAIL_PROVIDER` |
| AI | Claude API, or the connector | `ANTHROPIC_API_KEY`, `AI_MODEL`, `CONNECTOR_HOUSE_KEY` |
| Draft comparison only | OpenRouter, GPT-6 Luna | `OPEN_ROUTER_API_KEY`, `DRAFT_MODEL` |

## 4. Built but not used by the app yet

`backend/app/draft_rules.py` (LinkedIn messages and email written by code) and `backend/app/draft_llm.py` (the same by AI) follow the rules in [evidence/REFERRAL_MESSAGES_2026-12-02.md](evidence/REFERRAL_MESSAGES_2026-12-02.md). They are being compared; the app still uses the older AI drafts ([agents/linkedin.md](agents/linkedin.md)).

## 5. Not built

Payments, real email sending, Discord, timed "did you apply?" prompts, usage limits beyond the daily message cap, admin console, data export and deletion, production WhatsApp number, hosting, a separate worker and queue (agent work runs on threads in the API).

## 6. Tested

31 backend tests and the website build pass. Live runs with real models on real resumes and jobs: profile reading, Scout, referrals (9 jobs), every step on 5 jobs, the connector with Claude Code, and the message drafts (3 jobs). **Not tested live:** the Claude API path, the Codex path, WhatsApp end to end beyond the test number.

Stack: Python 3.12, FastAPI, PostgreSQL 16, Next.js with TypeScript, Gotenberg, Docker Compose.
