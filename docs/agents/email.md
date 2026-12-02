# Agent: Referral email

Status: built with AI; a code version and a second AI version exist and are being compared; 2 December 2026. Button: **Write referral emails**. The email opens in the user's Gmail with the address filled in; the user attaches the resume and sends it.

## Job

Write **one** referral email for the job, to the person whose address was found (or the first person if none was). One email a job: it is the rule the cost figures assume.

## Three versions

| Version | Where | State |
|---|---|---|
| In the app today | `agents.py` (`email`): Claude, one draft per person, up to 120 words | Used by the app |
| Code | `backend/app/draft_rules.py` | Built and tested; not used yet |
| AI with the rules | `backend/app/draft_llm.py` (OpenRouter, GPT-6 Luna) | Built and tested; not used yet |

## What a good email has (rules in [linkedin.md](linkedin.md); sources in [../evidence/REFERRAL_MESSAGES_2026-12-02.md](../evidence/REFERRAL_MESSAGES_2026-12-02.md))

- **Subject** with the person's first name and the role: "Ravi, referral request: Senior Azure Data Engineer role" (first name in the subject: 22.1% replies against 14.4% in one recruiter-email data set).
- **First line by person:** already connected, same school, or one result from the resume with its number (a colleague), or the role and fit (a recruiter).
- The **job link** and ID, one line of fit, a **direct ask**, "my resume is attached".
- **Two lines the person can paste into the referral form**, with no pronouns so they are right for anyone.
- An easy way to say no, then "Thanks in advance". About 100 to 150 words in all.
- "I've applied" only if the user pressed it.

## Comparison on 3 real jobs (2 December)

| | Code | AI (Luna) |
|---|---|---|
| Rules met (limits, link, way out, "attached") | all | all |
| Pronoun guessed for the user in the pasted lines ("He has…") | never | 5 of 6 emails |
| Reminder pasted inside the email | never | 3 of 6 |
| Greeting and sign-off present | always | sometimes missing |
| Cost for 900 jobs | **$0** | about **$0.61** |

The old Claude drafts (27 Nov) wrote the same body to all three people, wrote for people with no address, and once claimed experience the resume did not have ("refinery domain lines up with my recent work").

## Open

Choose the version; connect it to the app; real email sending is not built (Gmail link only).
