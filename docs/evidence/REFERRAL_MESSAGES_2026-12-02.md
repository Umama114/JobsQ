# Evidence: how to write a referral message (LinkedIn note, LinkedIn message, email)

Status: recorded 2026-12-02. The rules in section 3 are what the LinkedIn and Email drafts follow, in both the code version and the AI version ([draft_rules.py](../../backend/app/draft_rules.py), [draft_llm.py](../../backend/app/draft_llm.py)).

How strong the evidence is, used throughout:

- **Data**: measured on many messages, by someone with the numbers. Still correlation, not a controlled test.
- **Platform fact**: stated on the product's own help page.
- **Practitioner**: a named person's advice from their own experience. No numbers.
- **Unverified**: we could not find or open the source.

There is **no study that tests referral opening lines**. The data below is about recruiter messages, sales outreach and email in general. The practitioner advice is about referrals. Where the two meet, the rules below say so.

## 1. Data

| Source | Who / where | Date | What it measured | Result | Strength |
|---|---|---|---|---|---|
| [LinkedIn Talent Blog, "These InMails get the best response rates"](https://www.linkedin.com/business/talent/blog/talent-strategy/these-inmails-get-best-response-rates) | LinkedIn (company data) | 19 May 2022; data May 2021 to Apr 2022 | Tens of millions of recruiter InMails | Under 400 characters: +22% reply rate against average; up to 800: +5%; 800 to 1,200: about -6%; over 1,200: -11%. Only 10% of InMails are under 400. Individually sent: about +15% over bulk. LinkedIn calls these "guidelines, not ironclad laws". Recruiter to candidate, not referral | Data |
| [Belkins, "LinkedIn B2B outreach statistics: 2026 study"](https://belkins.io/blog/linkedin-outreach-study) (Expandi platform data) | Belkins (sales agency) | Updated 29 Jun 2026; data calendar 2025 | 11.5 million connection requests | With a note: 25.3% accepted, 8.2% replied. Without: 27.6% accepted, 5.3% replied. B2B sales, not referrals | Data |
| [Ashby, "Are referred candidates more likely to get hired?"](https://www.ashbyhq.com/talent-trends-report/reports/referrals) | Ashby (applicant tracking software) | 16 May 2025; data 2021 to 2024 | 38 million applications, 93,000 jobs | Application to interview: referred 40%, inbound 3%. Interview to offer: referred 16%, inbound 6%. Not controlled: referred people may simply be stronger | Data |
| [noon.ai, recruiting email length and subject lines](https://www.noon.ai/blog/articles/338-recruiting-email-length-reply-rate) | noon.ai (vendor), 1,000 recruiters each sent one cold email | 2026 | Recruiter to candidate email | 101 to 150 words replied best (16.1%); 151 to 200 worst (12.2%). First name in the subject: 22.1% against 14.4%. Question subjects 9.8% against 15.8% for statements | Data, vendor blog, small bands |
| [Backlinko, outreach study](https://backlinko.com/email-outreach-study) | Backlinko (Semrush) | n/a | 12 million outreach emails | Personalised body: +32.7% reply rate | Data |
| [Boomerang email study](https://www.inc.com/jessica-stillman/your-emails-are-36-percent-more-likely-to-get-a-reply-if-you-close-them-this-way.html) (reported by Inc.) | Boomerang | 2017 | 300,000+ email threads, mostly public forums | A thankful closing: 62% replied; "Thanks in advance": 65.7%; "Best": 51.2% | Data, not recruiting email |
| [Chu and Huang, "Building AI Agents to Improve Job Referral Requests to Strangers"](https://arxiv.org/html/2601.10726v1) | arXiv 2601.10726 | Jan 2026 | 11,358 referral requests on Blind | Predictive model of which requests get an offer to refer; the part we could read lists candidate features but reports no feature results. Outcome is an offer to DM, not a verified referral | Data, not causal |
| Flynn and Lake, "If you need help, just ask" (Journal of Personality and Social Psychology) | Stanford GSB | 2008 | Field and lab studies | People underestimate by up to about 50% how often others agree to a direct request for help. We read only a summary; the paper's page would not load | Unverified summary |

## 2. Platform facts and practitioner advice

| Source | Who | What they say | Strength |
|---|---|---|---|
| [LinkedIn Help, "Personalize invitations to connect"](https://www.linkedin.com/help/linkedin/answer/46662) | LinkedIn | Without Premium, a note can be added to up to **3 connection requests a month**; each note up to **200 characters**. Premium: unlimited personalised invitations | Platform fact, read 1 Dec 2026 |
| [LinkedIn blog, "Introducing Ask for a Referral"](https://www.linkedin.com/blog/member/product/introducing-ask-for-a-referral-making-it-easier-to-find-your-way-in) | LinkedIn, no byline | 19 Mar 2018. Tips: remind them how you know each other, say why you fit, say why you are interested; personalise the suggested message. Claims nearly 50% of recruiters call referrals the top source of quality hires | Platform advice, vendor claim |
| [Ruby Y, LinkedIn post, collected on LinkedIn "Top content: Referral request message templates"](https://www.linkedin.com/top-content/marketing/referral-marketing-techniques/referral-request-message-templates/) | Ruby Y (LinkedIn, about 10,000 followers). Says she was hired at a Fortune 500 company and, as a former hiring manager, got 10 to 20 referral requests a month and submitted 1 to 2. Her title and company are not stated | About 2025 | Give everything in one place: full name, phone, email, LinkedIn link, job ID, job link, location; name the resume file with name, title and location; write the referral blurb in first person so it can be pasted. "The easier you make my job, the more likely I'll submit your referral" | Practitioner |
| [TrySideDoor, "How to ask for a referral on LinkedIn"](https://www.trysidedoor.com/blog/how-to-ask-for-referral-on-linkedin) | Akshat Palriwala, founder of TrySideDoor (a paid job-outreach service for mid-career people in India) | 24 Nov 2026. Five parts: how you know them, exact role with job ID or link, two lines on fit, a clear ask, an easy way out. Under 150 words. Follow up once after 5 to 7 days. Ask one or two people per company. Its own figures: one email version got 15.1% replies and another 3.5% "from our own sending data", with no link or method; its own batch was 171 emails, 14 replies (about 8%) | Practitioner, commercial page; figures unverified |
| [Internships.com, "Networking message templates"](https://www.internships.com/blog/networking-message-templates) | Kira Hoenes, with the Internships.com editors (Chegg) | 15 Jul 2026, updated 21 Oct 2026. Mention the school in the first line; two or three sentences; "a first message that asks for a referral puts a stranger on the spot"; one follow-up after a week or two | Practitioner (student networking, not referrals) |
| LinkedIn posts collected under ["Ways to follow up after a referral request"](https://www.linkedin.com/top-content/sales/building-a-referral-program/ways-to-follow-up-after-a-referral-request/) | Austin Belcak (career coach): referral or warm introduction, follow up after 48 to 72 hours; no reply from a contact, follow up at 5 days, again 5 days later, then move on after 2 or 3 messages. Adam Broda: same 5 and 5 days. Jaret Andre (data career coach): 2 to 3 business days | 2025 to 2026 | Practitioner |
| LinkedIn posts collected under ["How to request a job referral by email"](https://www.linkedin.com/top-content/writing/email-writing-best-practices/how-to-request-a-job-referral-by-email/) | Pamela Skillings: do not write "I need a job"; name target titles and industry. Roshni Chellani: build rapport first, then mention what you want. Sahil Hans: attach the resume, give job title and ID, follow up after a few days. Jai Gopinathan: over 90% of messages to one Meta-related post used the same generic format | 2025 to 2026 | Practitioner |
| [Forbes, "The 5-sentence email that gets you job referrals"](https://www.forbes.com/sites/shodewan/2025/11/23/the-5-sentence-email-that-can-get-you-a-referral-at-any-company/) | Sho Dewan (Forbes contributor) | 23 Nov 2025. Cited by a ChatGPT report for a specific compliment up front and an "I know you're busy" way out. Forbes refused our fetch (403) | Unverified |
| ChatGPT report, cited authors | Stefanie Miller (LinkedIn): reference a post or bio detail, not "I love what you do". Apekshit Moudgil (Senior Product Manager, LinkedIn post): "I understand [Company] is hiring [Role]...", fit in one sentence, mention a shared connection. Neha Nooka: "Give me a referral at your company" is a guaranteed no. Ana Goehner: advice before a job ask. Theresa White: do not paste AI text unedited | 2025 | Practitioner, read only through the report's excerpts |
| [TryExponent referral guide](https://www.tryexponent.com/blog/guide-to-tech-job-employee-referral), [Rolevanta FAANG guide](https://rolevanta.com/blog/how-to-get-referrals-at-faang-2026) | Career sites | A referrer wants low risk to their name, little effort, a specific role, and a candidate who meets most requirements. Strangers with no earlier contact are often ignored; send a complete, matching LinkedIn profile | Practitioner, commercial |

## 3. What this means: the rules both versions follow

| # | Rule | Based on |
|---|---|---|
| R1 | A LinkedIn **note is at most 200 characters** and does not ask for the referral. Most people without Premium can add a note to only 3 requests a month, so the message sent **after they accept** carries the ask | LinkedIn Help; Internships.com |
| R2 | First line: use the first that is true. (1) already connected: say so; (2) same school or past employer as the person: say so; (3) engineer: one result from the resume, with a number if it has one; (4) recruiter: the role and the fit | Internships.com, LinkedIn's 2018 blog, Ruby Y; the order is our judgement |
| R3 | Name the exact role and give the job link (and the job ID when the post has one) | Ruby Y, TrySideDoor, TryExponent |
| R4 | Fit in one or two lines, from the resume only. Never claim what the job asks for unless the resume has it | Ruby Y, Moudgil; our own test (AI said refinery experience the resume lacked) |
| R5 | A direct ask, then an easy way to decline | TrySideDoor, Forbes (unread), Flynn and Lake (summary) |
| R6 | Make it easy to submit: say the resume is attached and add two lines they can paste into the referral form | Ruby Y, TrySideDoor |
| R7 | Email: subject names the role; body about 75 to 125 words; thank them. LinkedIn follow-up: under 80 words. Message sent only to the people we have, one email per job | noon.ai, TrySideDoor, Boomerang, LinkedIn InMail data |
| R8 | Different ask by person: recruiter (consider my profile), colleague (refer or short chat), manager or unrelated role (point me to the right person), already connected (refer me) | TryExponent, Rolevanta, Internships.com |
| R9 | Say "I've applied" only if the user pressed it. Do not open with "hope you're well". Do not mention referral bonuses | Our test; the ChatGPT reports and Ruby Y |
| R10 | One reminder after 5 days, then stop | Belcak, Broda, TrySideDoor |

## 4. What we could not establish

- A study that varies the opening line of a referral request. The TrySideDoor 15.1% against 3.5% is its own number and has no method.
- What engineers or recruiters at Google, Amazon, Microsoft, Meta or other large IT companies say about stranger requests, company by company. Only career sites and a few named LinkedIn posts. The one policy detail found: GitLab distinguishes a referral (worked with the person) from an endorsement (an acquaintance). A policy template notes referrals sent outside the company's own system may not earn the referral bonus.
- Reply rates for either version of our messages. We will record them once real messages are sent.

## 5. Two ChatGPT deep-research reports (downloaded 2 Dec 2026)

"Crafting Effective Referral Requests" and "Why Referrals Matter". Their sources are in the lists above where we opened them. Where the two reports disagree with each other, for example "do not ask for a referral in the first message" against a cold template that asks in the first email, the rules above choose: the LinkedIn note does not ask; the email and the post-accept message do. Neither report compared an AI version with a code version in any measured way.
