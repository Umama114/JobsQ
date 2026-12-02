# Agent: Referrals (find people who can refer you)

Status: built, **no AI**; 2 December 2026. Code: `backend/app/referrals.py`, `backend/app/websearch.py`. Button: **Find referrals**, beside **Open the job**.

## Job

For one job, find up to 3 people at the company who could refer the user, and one email address for one of them. The user opens each profile and checks it before writing.

## Why no AI

The first version asked an AI to search the web. Of 12 names it gave for 8 companies, 4 were right but founders or senior leaders, 1 had left, 3 had outdated titles and 4 were unclear. It also found **0** emails and cost $0.07 a job. Plain code with a search service finds the same people for **$0.003 a job**.

## How it works

1. **People the user already knows** come first (from the LinkedIn `Connections.csv` they uploaded in Settings).
2. **Search.** Two web searches through Serper: `site:linkedin.com/in "Company" engineer Bangalore` (colleagues in the job's line of work, with the job's city as a word) and the same for recruiters. If fewer than 3 people are in the city, one more search with "India". LinkedIn pages are **never opened**: only the title and text of each search result are read.
3. **Keep** only results that show the person works at that company ("shows a current role" or "lists this company"). Drop interns, students, ex-employees, and job-board names posing as companies. If profiles name different employers that only look alike, warn the user.
4. **Place.** People abroad are dropped for a job in India; the job's city comes first, the rest of India next, unknown place last.
5. **Choose 3:** mostly colleagues in the same line of work, plus a recruiter; executives ranked last.
6. **Find the mail domain** (the job post's website, else the domain with the most known addresses), then ask the email service for **one person at a time and stop at the first email**: Hunter (default) or Enrich.so. Hunter results scoring under 70 are dropped. Enrich.so cannot answer for companies that accept every address.
7. **Cache** the people for 30 days per company, job family and city. A job's referral search can be done **once** (a failed search can be retried).

## Output

Up to 3 people: name, role, profile link, whether a current role is shown, the email with how trusted it is ("verified by Hunter" or "unverified, may not arrive"), and a reminder that public search results can be out of date.

## Results in testing (9 real jobs)

| Measure | Result |
|---|---|
| Chosen people showing a place in India | 26 of 27 (1 showed none) |
| Dated as a current role | 20 of 27 (7 only list the company) |
| Email found, Hunter | 9 of 9 (7 confirmed, 2 on catch-all domains, 0 invalid) |
| Email found, Enrich.so | 7 of 9 |
| Serper against SerpApi and Firecrawl | 92 people against about 65 and 78; 2.3 seconds against 10.4 |

Nobody opened the profiles, so "the person really works there now" is not proven. A confirmed email means the mailbox exists, not that it is the right person.

## Cost

$0.003 for searches plus the email lookup: **$0.0245 (Hunter)** or **$0.0049 (Enrich.so)** per job. See [../PRICING.md](../PRICING.md).

## Risks

- **LinkedIn's User Agreement (section 8.2)** forbids copying LinkedIn information, even through search tools. Get legal advice before selling.
- Hunter's paid plans are sold only to businesses in India.
- Some companies do not count a referral made after the user applied through a job site; the app tells the user.

## Open

Use Hunter's LinkedIn-handle input for better matching; keep or drop the score-70 filter (a 65 was valid in one case).
