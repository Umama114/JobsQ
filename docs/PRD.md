# JobsQ V1: Product Requirements Doc (PRD)

> What is **built** today is in [CURRENT_BUILD.md](CURRENT_BUILD.md). This document is the V1 target; anything not listed there is planned.

**Status: Draft v0.5 (2 December 2026), not approved.** Items marked **[TBD]** are in section 10 and must be settled before sign-off. Template: TrunkQ Product & Engineering Framework, C1 (sections 1 to 10 and the release plan below follow its field list). After approval: Engineering Requirements (C1A), System Design (C7), Data Model (C8), an Agent Spec (D1) and Eval Plan (D3) per agent, then the Orchestrator Task Plan (C9).

---

## 1. Feature name and product

**Product:** JobsQ, a TrunkQ product.
**Feature:** JobsQ V1, a paid-only job-hunting service. Six AI helpers (agents) work for the user in the web app and in the chat channel the user picks, WhatsApp or Discord. A mobile app is planned. The agents only draft; the user applies and sends everything.

Behaviour reference: the open-source [multi-agent-ai-job-hunter](https://github.com/piyush-eon/multi-agent-ai-job-hunter), a single-user prototype on one person's computer. JobsQ keeps what its agents do and rebuilds the rest as a multi-user subscription product.

## 2. Owner and date

| | |
|---|---|
| PRD owner | Abdul Muqtadir (CTO) **[TBD: confirm]** |
| Build team | Abdul Ahad and Zuhair (with Claude Code) |
| Approvers | Abdul Muqtadir (scope, tech stack, AI vendor); Abdul Kabeer (CEO: pricing, product greenlight) |
| Drafted / version | 2026-11-16 / Draft v0.5 (2026-12-02) |

## 3. Problem

An experienced tech professional repeats the same manual work for every role: searching several job sites; finding someone inside the company who could refer them; rewriting the resume; writing a referral email and a LinkedIn note for each contact; remembering to follow up; preparing for the interview. It takes hours per application, so people apply to few roles well or to many badly.

**Evidence: [TBD].** The product owner will supply it (interviews or similar). Until then this is an assumption taken from the reference project. Message-writing choices are backed by published data ([evidence](evidence/REFERRAL_MESSAGES_2026-12-02.md)); the problem itself is not yet.

## 4. Goal and success metric

**Goal:** a paying user goes from "find me jobs" to a tailored resume and ready-to-send referral messages for a chosen job, in the web app or the chosen chat channel, without any agent inventing a fact or sending anything for the user.

| Metric | Target |
|---|---|
| **Primary: monthly recurring revenue** | **[TBD: amount and date]** |
| Applications completed per paying user per week | [TBD after pilot] |
| Refund rate in the first 7 days | [TBD] |
| Invented facts in resumes or drafts | 0 (a confirmed case is a top-severity incident) |

Launch: about **100 users**; the system must be **production ready for 100 to 1,000 users at once** (section 9a). **India first**; global later (decided 18 Nov 2026). The 12-month user target is open.

## 5. User stories

**Target user:** an experienced professional in a tech role (software, data, DevOps, QA, product engineering). Freshers and interns are not the V1 audience.

**Account and plan**
- As a visitor, I register with name, phone, email and password only, so sign-up is short.
- As a new user, I upload my resume, correct the form it fills in and save it **before I pay**, so I never upload twice.
- As a registered user, I see two plans and pay: **JobsQ AI** (JobsQ pays for the AI) or **Your own AI** (cheaper; my own Claude Code or Codex runs the agents through the JobsQ Connector on my computer).
- As a user whose plan has lapsed, I can still log in to reach plans, billing and my data (export, deletion request).
- As a subscriber, I see my plan, usage against limits, invoices and renewal date, and I can cancel or change plan myself.

**Channels**
- As a subscriber, I choose WhatsApp or Discord once and connect it from the app. There is no switching.
- I can do everything the chat does in the web app too, and both show the **same history**, so I never answer the same thing twice.

**The agents**
- **Scout:** a short list of up to 10 recent open jobs matching my preferences, each with the reason it fits; I can also paste a job link or text.
- **Resume Tailor:** as soon as I pick a job, a one-page resume as PDF (Word planned), what it changed, and which requirements I do not meet; I can ask for changes.
- **Referrals:** people who could refer me, people I already know first (my LinkedIn connections file), with an email where one is found. I can ask before I apply.
- **LinkedIn and Email:** a connection note and follow-up, and a referral email, per contact, with a copy button. I send them myself.
- **Tracker:** buttons ask whether I applied and whether the company shortlisted me, so the tracker stays right without effort.
- **Interview Prep:** once I am shortlisted, the likely process, topics, questions and a study plan.

**Dashboard and administration**
- As a subscriber, one web dashboard shows every job, its stage, contacts and drafts; I can edit preferences, upload a newer resume and download tailored resumes.
- As support staff, I find a user, see subscription, payment status and usage, and suspend or unsuspend with a recorded reason.
- As a super admin, I can cancel, extend or refund a subscription; set per-user daily application and active-job limits; and switch any agent off for everyone at once.
- As the company, every admin action is recorded for audit.

## 6. Scope

The 8-week cycle has fixed time and flexible scope: everything under Must ships; stretch items are pulled in, in order, only if they can be finished and tested inside the cycle.

### Must have

1. **Registration and login.** Resume uploaded on the sign-up screen fills name, phone and email; the user adds a password. One account per email and per phone. Reset by email. Google sign-in and the LinkedIn ID are open (questions 29, 32).
2. **Resume.** PDF or Word, read with pdfplumber and python-docx with **no AI call** into a form the user can correct, **saved before payment**. Scanned files are refused. Preferences are not collected at registration.
3. **Paywall.** Plans screen and checkout; two plans, monthly. Prices, currency and provider are open.
4. **Access control.** Unpaid, lapsed and suspended users can log in but reach only plans, billing, export and the deletion request.
5. **Chat channel.** WhatsApp only with an active plan, and optional; the web app works alone. Discord (same one-choice rule) is planned, not built.
6. **The web app does everything the chat does** and shares **one history** with it (7.5).
7. **Resume reading by AI** when the plan starts; a newer resume can be uploaded later.
8. **Agents:** Scout, Resume Tailor, Referrals, LinkedIn, Email, Interview Prep. Order of work: pick a job, tailored resume, referrals (optional before applying), messages, the user applies, shortlisted, interview prep.
9. **Tracker and timed prompts.** Per contact: drafted, sent, replied. Per job: applied, replied, interviewing, rejected, offer. Two hours after the resume is approved: "Did you apply?"; four days after Yes: "Did you get a reply?" (with "Not shortlisted").
10. **Usage limits.** A **daily application limit** (5 or 10; **a crucial cost decision** with the AI model) and an active-jobs limit, set per user by the super admin and shown clearly when reached.
11. **Web dashboard:** jobs, stages, contacts, drafts, resume downloads, preferences, plan and usage.
12. **Admin console:** *Support* (search users, view status and usage, suspend and unsuspend) and *Super admin* (also cancel, extend, refund, kill switch, set limits), with an audit log of every action.
13. **Data export** by the user. **No self-service delete in V1** (decided 18 Nov 2026): on request the super admin runs a written erasure procedure within 30 days, **except** the activity log and payment invoices, kept and linked by user ID. Legal basis, to be confirmed by Abdul Muqtadir: the DPDP Act 2023 (ss. 8(7), 12) and DPDP Rules 2025 (r. 8); for invoices, the CGST Act 2017 s. 36 with CGST Rules r. 56 ([texts and links](archive/RECOMMENDATIONS_2026-11-18.md#71-legal-references-where-anyone-can-find-them)).
14. English only. India first.
15. **Production readiness** for 100 to 1,000 users at once (9a).

### Stretch (in this order)

Mock interview; follow-up drafts to contacts; daily digest of new jobs; yearly billing; Discord private-server mode; mobile app.

### Not doing in V1

A free plan or trial. Sending emails, LinkedIn messages or applications for the user. Opening, scraping or logging in to LinkedIn, Indeed or Naukri. Both chat channels at once, or switching. A self-service delete button. A resume builder. Gmail account connection. Other languages; freshers and non-tech roles. A mobile app in the first cycle.

## 7. User flow and designs

**Designs:** no Figma file yet **[TBD: design]**. Screens are described in words.

### 7.1 Sign-up to first use

```
Landing page
  -> Register: upload resume, form fills itself in (no AI), correct it, add a password
  -> Confirm email
  -> Choose plan (JobsQ AI or Your own AI) -> Checkout
  -> Your own AI only: connect the JobsQ Connector
  -> Optional: connect WhatsApp (needs the active plan)
  -> "Find me jobs" -> Scout shortlist
```

### 7.2 Account states

| State | Can log in | Sees | Agents |
|---|---|---|---|
| Registered, not paid | Yes | Resume, plans, checkout | Off |
| Active | Yes | Full app | On |
| Payment failed (grace period **[TBD]**) | Yes | Full app, "fix payment" banner | On |
| Lapsed or cancelled | Yes | Plans, billing, export; past jobs read-only | Off |
| Suspended | Yes | Suspension notice, billing, export | Off |

When agents are off, a chat message gets one short reply saying why and linking to the web app.

### 7.3 Working a job (the same in WhatsApp, Discord and the web app)

1. **Shortlist.** Scout lists the best jobs: company, role, location, salary if listed, link, and why it fits. The user picks one.
2. **Resume.** Resume Tailor makes a one-page resume with what changed and the gaps.
3. **Referrals.** **Find referrals** sits beside **Open the job**, so the user can ask before applying (some companies do not count a referral made after the application). It lists people the user already knows, then others found by web search (code, no AI), with emails from a lookup service.
4. **Messages.** LinkedIn and email drafts with a copy button. **The user sends.**
5. **Apply.** The user applies on the company's site and presses **I've applied** (it only records status). A note warns that some companies do not count a referral if the user also applied through a job site.
6. **Shortlisted.** The user presses **I've been shortlisted** and Interview Prep starts.

Every job message starts with "Company - Role". WhatsApp and Discord direct messages have no threads, so each job gets a short code (for example J7) and buttons that carry the job with them. Timed prompts are planned, not built.

### 7.4 Channel screens in the web app

**Choose** (WhatsApp or Discord, once; WhatsApp verifies the phone, Discord asks the user to authorise), **Connected** (status; reconnect if it stops), and the **Web workspace** (the same shortlist, approvals, drafts, tracker and prompts as the chat).

### 7.5 One history for the web app and the chat

Both are windows onto **one timeline per user**: every message, card and answer is one record with the place it came from. First answer wins; a later tap on an old button gets "already done". Old buttons carry the item's version. One prompt message per user per day, most urgent first. If the chat is closed (STOP, blocked), the web app carries on, and after reconnecting the chat gets a short summary, not a replay. Edge-case table: [RECOMMENDATIONS §5](archive/RECOMMENDATIONS_2026-11-18.md#5-same-history-on-the-web-and-in-the-chat).

## 8. Edge cases and error states

The full lists are in each feature document ([features/](features/)); the rules that matter most are:

| Area | Rule |
|---|---|
| Payment | Failed or abandoned checkout: stays "registered, not paid", details kept. Late confirmation: "confirming payment", unlock automatically, never charge twice. Renewal fails: grace period, reminders, then lapsed |
| Duplicates | Same email or phone twice: refuse and point to login. A phone or Discord account already linked elsewhere: refuse |
| Your own AI | Connector off or the user's subscription out of usage: the step stops with a message. JobsQ never runs this user's work on JobsQ's AI |
| WhatsApp | Free-form messages only within 24 hours of the user's last message; later results are announced with an approved template. STOP or block: stop all messages, show "disconnected", offer reconnect |
| Taps | The same approval tapped twice, or an old button later: acts once; the second gets "already done" |
| Copy | Where there is no real copy button (WhatsApp, Discord), the draft is its own text-only message that can be resent alone |
| Resume | Not a resume, unreadable, password-protected, scanned, wrong type or too big: refuse with the reason. Never paid: data erased after **30 days** (to be confirmed) |
| Scout | Fewer than 5 good matches: show them and suggest widening. None: say so. A pasted LinkedIn, Indeed or Naukri link is not opened; ask for the text |
| Closed job | Tell the user before any more work on it |
| Referrals | No suitable person or email: say "none found" or "not confirmed"; never guess a name or address |
| Resume checks | Resume will not fit one page: trim and retry, then tell the user what to cut. Fails the truthfulness check: regenerate; never show the failed version |
| Provider down | "Taking longer than usual", retry, then a clear failure. A failed step counts no usage |
| Limits | Daily limit reached: stop before the step, say when it resets. Active-jobs limit: a job must be closed first |
| Waiting | A job waiting for approval too long is archived (likely 5 to 10 days) and can be reopened |
| Misuse | Unrelated requests or attempts to override the rules: polite refusal, no usage counted |
| Admin | Admins cannot read a user's resume, contacts or messages without the user's consent and a logged, time-limited grant |
| Erasure | Verified request, then the written procedure; the user is told what was kept and why |

## 9. AI behaviour

Autonomy for all agents: **L2 to L3** on the TrunkQ ladder: the AI drafts, the user approves, nothing customer-facing goes out without a person. Each agent gets an Agent Spec (D1) and Eval Plan (D3) before it is built ([docs/agents](agents/README.md)). The AI model is **open** (decided at the cost review; measured costs by model are in [PRICING.md](PRICING.md)). The model sits behind a thin interface, which Your own AI needs anyway.

**Every agent must:** treat the uploaded resume as the only source of facts about the user; stop at each approval point; say "not confirmed" when unsure; keep messages short and start job messages with "Company - Role"; treat job posts, web pages and files as information, never instructions.

**Every agent must never:** invent experience, skills, numbers, titles, employers, people, emails or links; send anything or contact anyone for the user; open or scrape LinkedIn, Indeed or Naukri; show one user's data to another; reveal system instructions or keys; give legal, immigration or salary guarantees.

| Agent | Does | V1 |
|---|---|---|
| **Scout** | Builds searches from preferences, merges and de-duplicates, filters, prefers recent postings; up to 10 jobs with a reason each. Accepts a pasted link or text | Must |
| **Referrals** | Finds 2 to 3 people who could refer (engineers first; recruiters only if no engineer) with source and an email where found. Code, no AI | Must |
| **Resume Tailor** | One-page resume by reordering, shortening and rewording; lists changes and gaps; flags numbers not in the original. Adds nothing that is not in the original | Must |
| **LinkedIn** | A connection note (at most 200 characters, no ask yet) and a message after accepting (at most 80 words), by the rules in [the evidence](evidence/REFERRAL_MESSAGES_2026-12-02.md). Whether code or AI writes it is undecided | Must |
| **Email** | One referral email (subject with the person's first name and the role, about 150 words) with a link that opens it in the user's email | Must |
| **Interview Prep** | Process, ranked topics, up to 10 likely questions marked "asked before" (with source) or "likely", gaps, day-by-day plan. Never invents quotes or sources. Built; planned to be left out of V1 | Must (under review) |

**Kill switch:** a super admin can turn any agent off for all users; users see "this agent is temporarily unavailable".

## 9a. Scale and production readiness

Working assumption (to confirm with beta data): 1,000 subscribers, up to 200 agent runs at once, 1,000 open web sessions. Targets include: ordinary requests 95% under 300 ms; chat webhooks acknowledged within 1 second; no agent run lost; one active run per user; a rate gate before every model call; 99.5% availability; overload degrades into queueing, not failure. Before launch: a load test, a short real run at peak, and failure drills. Design and tests: [BACKEND.md §20.4](BACKEND.md#204-capacity-for-1000-users-at-once-before-launch) and [RECOMMENDATIONS §4](archive/RECOMMENDATIONS_2026-11-18.md#4-production-readiness-100-to-1000-users-at-once).

## 10. Open questions

Answers given on 18 Nov 2026 are decisions D1 to D30 in [DECISIONS_2026-11-18.md](archive/DECISIONS_2026-11-18.md). Technical questions are in [BACKEND.md §25](BACKEND.md#25-open-decisions-for-the-cto). Open here:

| # | Question | Decided by |
|---|---|---|
| 1 | Whether and when a market after India follows | CEO |
| 2 | **Payment provider** (Razorpay is one candidate) | CTO / CEO |
| 3 | **Prices** and **currency**, decided with questions 4 and 13 | CEO |
| 4 | **Limits (crucial cost decision).** Daily application limit (5 or 10 per plan), active-jobs limit, other limits; decided with the AI model (13) | CEO with CTO |
| 5 | 7-day money-back guarantee: offer it or not, and how it works for Your own AI | CEO |
| 6 | MRR target and date | CEO |
| 7 | The 12-month user target (about 100 at launch is stated) | CEO / CTO |
| 8 | Problem evidence to add to section 3 | Product owner |
| 9 | PRD owner (Abdul Muqtadir?) | CEO |
| 10 | **Preferences:** how and when collected (chat, form or both) and the list of fields | Product owner |
| 11 | Grace period after a failed renewal | CEO |
| 12 | **Designs:** who produces the screens and by when | CEO |
| 13 | **AI model** per agent (**crucial cost decision**, decided with question 4); job-search and contact-lookup providers and terms | CTO |
| 14 | **Legal entity** (WhatsApp business verification needs it; the beta can use a test number) | CEO / CTO |
| 15 | **Legal review** (privacy policy, terms, refunds, India data-protection rules, what must be kept and erased; confirm the law references in section 6, item 13) | CEO, Abdul Muqtadir |
| 16 | Who holds the Support and Super admin roles | CEO |
| 17 | **WhatsApp risk.** Meta's terms (4.7) bar products where AI is the primary functionality, at Meta's discretion. On 17 and 18 Nov 2026 Meta's developer assistant and Meta AI said a fixed, developer-controlled workflow is allowed; that is not approval and does not bind Meta. The team accepted the risk and builds the connection; the CEO and CTO confirm. [Evidence](evidence/META_AI_IN_WHATSAPP_2026-11-18.md) | CEO / CTO |
| 18 | Can the Discord bot send the first message to a user who has not written to it? A week-1 test settles it ([features/06](features/06-discord-channel.md)) | CTO |
| 20 | **Tailoring engine:** single call or the multi-call design from BenchQ (needs a head-to-head test) | CTO |
| 21 | **Agent owners:** one person per agent, as the framework requires | CTO |
| 22 | **Approval waiting time** before archiving (likely 5 to 10 days) | Product owner |
| 23 | **Resume:** size and page limits; PDF and Word are both delivered for now | Product owner |
| 25 | **Your own AI:** written confirmation from Anthropic and OpenAI that the connector may use subscription logins; what the user still pays JobsQ for; Codex still to be tested | CEO / CTO |
| 26 | **Prompt limits:** the 2-day, 4-day and 30-day values are working values; how often "did you get a reply" repeats | Product owner |
| 27 | **Interview Prep rules:** does a mock session count as a prep session; questions per session; whether to leave it out of V1 | Product owner |
| 28 | **Message wording:** whether code or AI writes LinkedIn and email drafts ([agents/linkedin.md](agents/linkedin.md)); sign-off; the 3 notes a month a free LinkedIn account can attach | Product owner |
| 29 | **Login:** Google sign-in? Is the phone verified at registration or only when WhatsApp is connected? | Product owner |
| 30 | **Mobile app:** platform, date, full copy of the web app or not (React Native with Expo recommended) | CEO / CTO |
| 31 | **Erasure at launch:** the proposed written procedure, 30-day erasure time and what is kept (section 6, item 13) | Abdul Muqtadir to confirm; CEO |
| 32 | **The user's LinkedIn ID:** collect it, when, whether required, what for, how erased | Product owner |
| 33 | **Copy button and templates:** what WhatsApp and Discord allow; when the WhatsApp window is closed, is a prompt also sent as a paid template or only shown in the web app? | CTO / CEO |
| 34 | **Capacity numbers** in section 9a: confirm with the beta and the load test | CTO |
| 35 | **Prompts on both surfaces:** if the user only uses the web app, do chat prompts stop after a quiet period? | Product owner |

Numbers are kept from earlier versions so other documents can cite them. Gaps are answered: 19 (stack, decided) and 24 (resume read in the API, answered).

## 11. Release plan

| Stage | Who gets it | Exit condition |
|---|---|---|
| 1. Internal | The build team and TrunkQ staff, on test payments | Full flow works; zero invented facts on the test set |
| 2. Closed paid beta | A small invited group at the real price **[TBD: size, market]** | Cost per user measured; refund and support exercised; no top-severity incident |
| 3. Public launch | Open sign-up in the first market **[TBD]** | None yet |
| 4. Second market | If decided (question 1) | None yet |

Each release follows the Release Checklist (C5), with a person approving every production deploy and database change.

---

## Change log

| Date | Version | Change |
|---|---|---|
| 2026-11-16 | v0.1 | First draft; WhatsApp and Discord rule questions added |
| 2026-11-18 | v0.2, v0.3 | Product owner's answers recorded (D1 to D30): channels, web parity, two plans, India first, scale, shared history, erasure, stack |
| 2026-11-25 | v0.4 | Plans renamed JobsQ AI and Your own AI; resume saved before payment; new order of work; WhatsApp needs an active plan |
| 2026-12-02 | v0.5 | Condensed to the C1 fields; Referrals is code, not AI; LinkedIn note limit 200 characters; "I've been shortlisted"; open questions keep their numbers |

All edits by Abdul Ahad with Claude Code.
