# Agent: LinkedIn messages

Status: built with AI; a code version and a second AI version exist and are being compared; 2 December 2026. Button: **Write LinkedIn messages**. The user sends every message themselves; JobsQ never logs in to LinkedIn.

## Job

For each person found by the referral step, write: a **connection note**, the **message to send after they accept**, and a **reminder** for 5 days later.

## Three versions

| Version | Where | State |
|---|---|---|
| In the app today | `agents.py` (`linkedin`): Claude, note up to 300 characters, follow-up up to 80 words | Used by the app. Does not follow the rules below |
| Code | `backend/app/draft_rules.py`: no AI | Built and tested; not used yet |
| AI with the rules | `backend/app/draft_llm.py`: OpenRouter, GPT-6 Luna | Built and tested; not used yet |

Which one the app uses is decided from the comparison below.

## The rules (R1 to R10, with sources in [../evidence/REFERRAL_MESSAGES_2026-12-02.md](../evidence/REFERRAL_MESSAGES_2026-12-02.md))

1. A **note is at most 200 characters** (LinkedIn's limit; non-Premium accounts can add a note to only **3 requests a month**) and does **not** ask for the referral.
2. First line, the first that is true: already connected; same school; **one result from the resume with its number** (colleagues); the role and fit (recruiters).
3. Name the role and company; give the job link, and the job ID when the post has one.
4. Fit from the resume only; never claim what the job asks for.
5. Ask directly, then an easy way to say no.
6. Offer the resume.
7. After-accept message: at most 80 words.
8. Different ask by person: recruiter (consider my profile), colleague (refer or chat), manager or other team (point me to the right person), already connected (refer me).
9. Say "I've applied" only if the user pressed it. No "hope you're well", no bonus talk, no emojis.
10. One reminder after 5 days, then stop.

## Comparison on 3 real jobs (2 December)

| | Code | AI (Luna, 2 runs) |
|---|---|---|
| Notes within 200 characters, no referral ask | all | all |
| Follow-ups within 80 words | all | all |
| False "I've applied" | none | none |
| Greets the person in the note | 9 of 9 | 3 of 17 |
| Whole job title pasted (with "\|" and contract terms) | no | yes in one job |
| Tracking text left in the link | no | yes |
| Wording | same frames each time | more varied, more natural |
| Cost for 900 jobs | **$0** | about **$1.09** for LinkedIn ($1.70 with the email) |
| Time | instant | 15 to 22 seconds per job |

The old Claude drafts (27 Nov) said "I've applied" when the user had not, in 3 of 3 follow-ups.

## Not measured

Whether either version gets more replies. That needs real messages sent and tracked.

## Open

Choose the version; connect it to the app; change the app's limit from 300 to 200 characters; add the 5-day reminder to the tracker.
