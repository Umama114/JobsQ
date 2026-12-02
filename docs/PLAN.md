# JobsQ plan

Status: 2 December 2026. Draft, not approved. A first working build exists ([CURRENT_BUILD.md](CURRENT_BUILD.md)). Cost: [PRICING.md](PRICING.md).

## 1. What JobsQ is

A paid job-hunting service for people in India. A user uploads a resume and six AI helpers find jobs, tailor the resume, find people who can refer them, and write the messages. **The helpers only draft. The user applies and sends everything.** Nothing is ever sent or applied for them.

The problem: applying through job sites gets a small share of replies, and a referral from an employee gets far more (in Ashby's data, 40% of referred applications reached an interview, against 3% of ordinary ones). Finding the right person and writing to them takes hours for each job. JobsQ does that work in minutes.

## 2. How a user works one job

| Step | What happens | Done by |
|---|---|---|
| 1 | **Find jobs**: searches job sites, drops clearly senior titles, ranks the rest | Code + AI |
| 2 | The user picks a job. **Resume tailored** to it: one page, PDF, real experience only | AI + code checks |
| 3 | **Find referrals**: people the user already knows there, then people found on the web, with one email address | Code only |
| 4 | **LinkedIn messages** and a **referral email** for those people | Code or AI (being compared) |
| 5 | The user **applies** on the company's site, ideally after asking for the referral (some companies don't count a referral made after applying) | User |
| 6 | **I've applied** records the status. **I've been shortlisted** starts interview prep | User |

The same steps work on the website and on WhatsApp (`find jobs`, `A1 referrals`, `A1 linkedin`, `A1 email`).

## 3. Plans

| Plan | Who pays for the AI | How it runs |
|---|---|---|
| **JobsQ AI** | JobsQ | Claude API, nothing to set up |
| **Your own AI** (cheaper) | The user | A small **JobsQ Connector** program on the user's computer runs the work with their own Claude Code or Codex subscription |

No free plan. Prices are open: [PRICING.md](PRICING.md) gives the cost each plan must beat.

## 4. The agents

| Agent | Plan file | Method |
|---|---|---|
| Scout (find jobs) | [agents/scout.md](agents/scout.md) | Job search APIs, then AI ranking |
| Referrals | [agents/researcher.md](agents/researcher.md) | Web search, filters and an email lookup. **No AI** |
| Resume Tailor | [agents/resume-tailor.md](agents/resume-tailor.md) | AI writes, code checks one page and new numbers |
| LinkedIn | [agents/linkedin.md](agents/linkedin.md) | Rules from research; code and AI versions |
| Email | [agents/email.md](agents/email.md) | Same rules; code and AI versions |
| Interview Prep | [agents/interview-prep.md](agents/interview-prep.md) | AI with web search. Built, planned to be left out of V1 |

Principle: **code decides the flow and checks the output; the AI is used only where judgment or writing is needed.** Every AI call is recorded with its tokens so cost per user is known.

## 5. Where we are

| Area | State |
|---|---|
| Website, accounts, resume reading, tracker, notes | Built |
| The six agents and the general assistant | Built; being measured and improved |
| WhatsApp (Meta's test number), connector for "Your own AI" | Built |
| Referral search without AI (Serper, Hunter or Enrich.so) | Built, tested on 9 real jobs |
| Referral message rules and the code and AI versions | Built, tested on 3 jobs; **not yet used by the app** |
| Payments, real email, Discord, admin console, data export and deletion, production WhatsApp number, hosting | **Not built** |

Tests: 31 backend tests pass. Live checks on real resumes and jobs are recorded privately by the team (they contain real names).

## 6. What we do next

| # | Next step | Why |
|---|---|---|
| 1 | Decide code or AI for LinkedIn and email drafts, then connect it to the app | Drafts cost $0 by code or about $1.70 a month on Luna, against $7 to $146 on Claude ([PRICING.md](PRICING.md)) |
| 2 | Fix long resumes being cut off (the AI reads the first 14,000 characters; a 7-page resume is about 22,000) | The tailored resume lost education and certifications in the test |
| 3 | Reduce the "Find jobs" cost ($19.86 a month, the largest line at Haiku prices) | Cheaper search or fewer searches |
| 4 | Limit LinkedIn notes to 200 characters (the app allows 300), and tell users that LinkedIn lets non-Premium accounts add a note to only 3 requests a month | LinkedIn's help page |
| 5 | Measure reply rates of the messages once real users send them | No study shows which opening works best ([evidence](evidence/REFERRAL_MESSAGES_2026-12-02.md)) |
| 6 | Add payments, real email, hosting, a worker and queue | Needed to launch |

## 7. Decisions still open

| # | Decision | Owner |
|---|---|---|
| 1 | Plan prices, the payment provider and the currency | CEO, CTO |
| 2 | Written approval from Anthropic and OpenAI before charging for "Your own AI" | CEO, CTO |
| 3 | **LinkedIn's User Agreement (section 8.2) forbids copying LinkedIn information, even through search tools.** Referral search reads search-result text only, but a lawyer must clear it before JobsQ is sold | CEO, legal |
| 4 | Hunter's paid plans are for businesses in India only; confirm the entity and terms | CEO, legal |
| 5 | The remaining WhatsApp risk: Meta's replies are not pre-approval ([plan](WHATSAPP_VERIFICATION_PLAN.md)) | CEO, CTO |
| 6 | Legal entity, and deleting data on request (DPDP Act 2023) | CEO, legal |
| 7 | Which AI model each step uses | CTO |
| 8 | Whether interview prep, Discord and the mobile app are in V1 | CEO, CTO |

## 8. Where to read more

[README.md](README.md) lists every document. Product requirements: [PRD.md](PRD.md). How the system fits together: [ARCHITECTURE.md](ARCHITECTURE.md).
