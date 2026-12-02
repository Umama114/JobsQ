# JobsQ architecture

Status: 2 December 2026. How the system fits together, in plain words. What is built is in [CURRENT_BUILD.md](CURRENT_BUILD.md). The long V1 design (data model, API, security, operations) is [BACKEND.md](BACKEND.md); use it for detail.

## 1. The system on one page

```
  USER                      JOBSQ (Docker)                        OUTSIDE SERVICES
  ----                      --------------                        ----------------
  Website (Next.js)  ---->  API (FastAPI)  ---->  PostgreSQL
  WhatsApp app  <--> Meta -> webhook ----^          ^
                                |                   |
                         message engine -> agents --+--> Claude API (JobsQ AI plan)
                                |             |
                                |             +--> job search: JSearch, SerpApi (Google Jobs)
                                |             +--> web search: Serper  (people, websites)
                                |             +--> email lookup: Hunter or Enrich.so
                                |             +--> Gotenberg (prints the resume PDF)
                                |
                         "Your own AI" plan:  task queue (ai_tasks) <--> JobsQ Connector on the user's PC
                                                                         (their Claude Code or Codex)
```

Discord, payments and a separate worker and queue are planned, not built.

## 2. Two rules that shape everything

1. **Code decides the flow and checks the result. The AI is called only for judgment or writing**: reading a resume, ranking jobs, tailoring, and (for now) the message drafts. Searching, filtering, links, files, access checks and the next step are ordinary code. The referral search uses no AI.
2. **Agents only draft.** Nothing is sent, posted or applied for the user, and no agent opens LinkedIn, Indeed or Naukri pages.

## 3. How the AI is called

| Case | Path |
|---|---|
| JobsQ AI plan, `ANTHROPIC_API_KEY` set | Claude API (`AI_MODEL`) |
| JobsQ AI plan, no key (development) | JobsQ's own connector on the developer's PC |
| Your own AI plan | The user's connector: it asks JobsQ for work, runs it with their Claude Code or Codex in an empty folder, and sends the answer back. It only makes outgoing requests |
| Draft comparison (not in the agents yet) | OpenRouter, model `openai/gpt-6-luna`, in `backend/app/draft_llm.py` |

Work for the connector waits in the `ai_tasks` table. Every call is recorded in `ai_calls` (time and tokens), so cost per user and per agent is measured.

## 4. Stack

| Part | Built | Planned |
|---|---|---|
| Website | Next.js, TypeScript | Hosting |
| API | Python 3.12, FastAPI, Docker | Separate worker and queue (today agent work runs on threads in the API) |
| Database | PostgreSQL 16 | Managed database, migrations, backups |
| PDF | Gotenberg | Word output |
| Channels | Website, WhatsApp (Meta test number) | Production WhatsApp number, Discord |
| Money | Test mode only | Razorpay or Stripe |

Main tables: `users`, `subscriptions`, `profiles` (resume text and the AI's reading of it), `scout_runs` (job lists), `applications` and `thread_messages` (one job and its conversation), `files`, `connections` (the user's LinkedIn contacts), `referral_searches` (30-day cache of people found), `ai_tasks`, `ai_calls`.

## 5. What happens when a user signs up

1. The sign-up page reads the uploaded **resume with no AI** and fills the form; the user corrects it and sets a password.
2. The account is created (one per email and per phone number), the email is confirmed, and the resume is saved **before payment**.
3. The user starts a plan (test mode today). The AI then reads the saved resume into a profile.
4. "Your own AI" only: make a connector key and start the connector.
5. Optional: connect WhatsApp (needs an active plan). The site shows a code; the user sends it from their phone.

## 6. Who may use the service

On every request and message the access level is worked out fresh from the subscription dates: **full** (active, before the end date), **limited**, or **suspended**. Only `full` runs agents; others get one fixed reply. Nothing stores "subscription ended", so it cannot go out of date.

## 7. One WhatsApp message, there and back

1. Meta calls the webhook; the signature is checked first. An unknown number gets "sign up first".
2. Access is checked. The daily message cap and one-at-a-time handling per user apply.
3. What the user wants is found by the cheapest sure method: a tapped button, a reply to one of our messages, a job code (`A1 referrals`), a pattern (`find jobs`, `go 1,3`, `status`), then the words themselves. Otherwise: "I didn't catch that" and the menu.
4. The agent runs in the background; the result is saved for the website and sent on WhatsApp, with the PDF attached for a tailored resume.

Each job is sent as its own message so WhatsApp builds a link preview card.

## 8. When something fails

| Failure | What happens |
|---|---|
| AI slow or down | Retry once; then a clear message, nothing counted |
| Job search service down | The other service is used if there is one |
| Resume does not fit one page | One shorter retry, then the user is told |
| Tailored resume has numbers not in the original | The numbers are flagged to the user |
| Referral search or email service out of credits | The people are still shown; the email is marked missing |
| Search for referrals already done for this job | Blocked with a message (a failed search can be retried) |
| Connector closed | The user is told to open it; queued work fails after 15 minutes |
