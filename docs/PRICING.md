# JobsQ pricing and cost

Status: 2 December 2026. Prices were read from the vendors' own pages (25 Nov to 2 Dec) and every AI figure comes from a measured run, not an estimate. All amounts are US dollars before tax.

## 1. What JobsQ charges

**Not decided.** There is no free plan. Two plans exist in the product (see [PLAN.md](PLAN.md)):

| Plan | Who pays for the AI | What it costs JobsQ per user per month (section 3) |
|---|---|---|
| **JobsQ AI** | JobsQ | Search, email lookup **and** AI |
| **Your own AI** | The user, through their own Claude Code or Codex subscription | Search and email lookup only |

The price of each plan must be set above its cost line below, plus payment fees, hosting, tax and support, which are not counted here.

## 2. How the cost is worked out (one fixed set of assumptions)

Worst case for one user, so nothing here is a hopeful number:

- **30 jobs a day, 900 a month**, every one taken through all steps.
- **One referral email per job**, found every time: people are tried one at a time and the search stops at the first email.
- **Find jobs:** 225 searches a month (4 jobs taken per search; a search returns up to 8).
- **No interview prep** (planned to be left out of V1).
- Smallest paid plan of each vendor (section 4). Referral drafts: the AI version, unless stated.
- AI tokens were **measured** on a real 7-page resume on 27 Nov (Claude Haiku 5.5 through Claude Code, hidden overhead included). Sonnet and Opus use the same tokens at their own prices.

## 3. Cost per user per month

### By part (Haiku, 900 jobs)

| Part | With Hunter | With Enrich.so |
|---|---|---|
| Read resume (once) | $0.01 | $0.01 |
| Find jobs (AI, SerpApi, JSearch) | $19.86 | $19.86 |
| Tailor resume | $4.70 | $4.60 |
| Referrals: find people (Serper, 3 searches a job) | $2.70 | $2.70 |
| Referrals: one email a job | $22.05 | $4.41 |
| LinkedIn messages (AI) | $3.58 | $3.61 |
| Referral email (AI) | $3.72 | $3.87 |
| **Total** | **$56.61** | **$39.06** |

### Total by AI model

| Model | Hunter | Enrich.so | Drafts by code instead of AI (Hunter / Enrich) |
|---|---|---|---|
| Haiku 5.5 | $56.61 | $39.06 | $49.32 / $31.57 |
| Sonnet 5.5 | $309.01 | $293.17 | $163.30 / $143.58 |
| Opus 5.5 | $574.72 | $560.66 | $283.28 / $261.48 |

Drafts written by the GPT-6 Luna model on OpenRouter cost **$1.70** a month in place of the AI drafts (Haiku: $7.30; Sonnet: $145.72), so the Haiku total with Luna drafts is $51.02 (Hunter) or $33.27 (Enrich). Source of the draft rules: [evidence](evidence/REFERRAL_MESSAGES_2026-12-02.md).

### Plan "Your own AI" (no AI cost to JobsQ)

Find-jobs searches ($18.56) + people search ($2.70) + emails: **$43.31 with Hunter, $25.67 with Enrich.so**, and $0 for drafts when written by code.

### Where the money goes

At Haiku prices the two biggest lines are **Find jobs ($19.86)** and **Hunter emails ($22.05)**. At Sonnet and Opus prices the AI writing (resume, LinkedIn, email) dominates, which is why the model choice matters more than any vendor choice.

## 4. Vendor prices used

### AI models (per million tokens: input / output)

| Model | Price | Note |
|---|---|---|
| Claude Haiku 5.5 | $0.10 / $0.50 | cache write $0.20, read $0.01 |
| Claude Sonnet 5.5 | $2 / $10 | cache write $4, read $0.10 |
| Claude Opus 5.5 | $4 / $20 | cache write $8, read $0.20 |
| GPT-6 Luna (OpenRouter) | about $0.10 / $0.50 | derived from the charges (cache write $0.025, read $0.01); the page lists several routes from $0.05 to $0.20 |

### Email lookup (one email = one lookup; a miss is free)

| Service | Smallest plan that covers 900 | Per email | In our nine-job test |
|---|---|---|---|
| **Hunter** (default) | Starter $49: 2,000 emails | $0.0245 | 9 of 9 found, 7 confirmed, 0 invalid |
| **Enrich.so** (optional) | Growth $49: 100,000 credits = 10,000 emails (10 credits each) | $0.0049 | 7 of 9, 5 confirmed, 1 invalid; no answer for companies that accept all addresses |
| Skrapp | Professional $39: 2,000 emails (API access on this plan unconfirmed) | $0.0195 | 9 of 9, 6 confirmed, 1 invalid |
| Others tested | Datagma $49 (3,000), Tomba $49 (2,500), Icypeas $19 (1,000) | | Datagma 7 of 9, Icypeas 5 of 9, Tomba not finished |

Choice: Hunter for the first users; Enrich.so from about 3 users, when its $49 plan is shared. Hunter's paid plans are sold only to businesses in India.

### Web search (finding people and websites)

| Service | Plan | Per search |
|---|---|---|
| **Serper** (default) | $50 for 50,000 searches, valid 6 months | $0.001 |
| SerpApi | $25 a month for 1,000; $75 for 5,000 | $0.025 / $0.015 |
| Firecrawl | $19 for 5,000 credits (2 credits a search) | $0.0076 |

Serper returned the most people (92 against 78 for Firecrawl and about 65 for SerpApi on the same 8 companies) and was the fastest (2.3 seconds against 10.4).

### Job data

JSearch $25 a month for 10,000 requests ($0.0025 each); Google Jobs through SerpApi, $0.025 a search.

### WhatsApp (Meta, from 1 Oct 2026, India)

| Message | Price |
|---|---|
| A reply inside the user's 24-hour window (service) | $0.0014 each; the first 1,000 a month per number are free |
| A template sent outside the window (utility) | $0.0014 each, from the first |
| A template Meta classes as marketing | $0.0118 each |

At 250 to 500 messages a user a month: **$0.35 to $0.70 per user**. This is a planning figure for message volume, to be replaced by a measurement. Tax and any partner fee are extra.

## 5. Still unknown

- The plan prices, the payment provider and its fees.
- The real cost of the Claude API path (all AI figures above went through Claude Code).
- Which model the product uses for each step: the totals show what each choice costs.
- Whether the daily limit stays at 30 jobs.

## 6. How one AI line is worked out (example)

One LinkedIn call, measured 27 Nov on Haiku: 7,742 new input tokens, 9,888 cache-write tokens, 658 cache-read tokens, 2,430 output tokens. At Haiku prices ($0.10 in, $0.20 cache write, $0.01 cache read, $0.50 out per million) that is $0.00397; times 900 jobs = **$3.58**. The same tokens at Sonnet prices ($2, $4, $0.10, $10) are $0.0794, so **$71.46**; at Opus prices ($4, $8, $0.20, $20), $0.1588, so **$142.92**. This is why one step runs from $3.58 to $143: the tokens are the same and the price is 1x, 20x and 40x. Other 900-job figures by the same method: referral email $3.72 / $74.26 / $148.51; resume tailoring $4.70 / $93.90 / $187.80 (Haiku / Sonnet / Opus).
