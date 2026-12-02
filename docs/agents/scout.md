# Agent: Scout (find jobs)

Status: built; 2 December 2026. Code: `backend/app/agents.py` (`scout`), `backend/app/jobsearch.py`.

## Job

Give the user up to 8 recent jobs that fit them, best first, each with a short reason. The user picks one to work on.

## How it works

| Step | Who | What |
|---|---|---|
| 1 | AI | Turns the user's preferences (roles, locations, level, remote, minimum salary) and profile into 2 or 3 searches, and lists title words that mean "too senior" (Lead, Principal, Manager) |
| 2 | Code | Runs each search on **JSearch** and **Google Jobs through SerpApi**, merges duplicates. Results are cached for 6 hours per query |
| 3 | Code | Drops titles containing the "too senior" words |
| 4 | AI | Reads up to 60 results (title, company, place, salary, a 400-character snippet) and picks 5 to 8 that fit: drops wrong place or level, applies the minimum salary only when a salary is listed. Gives "why" in under 14 words and a match number from 0 to 100 |
| 5 | Code | Takes the links and details from the real results, never from the AI |

If one search fails the others still run. If all fail the user is told to try again.

## What it uses

The user's preferences and profile; the resume's first 14,000 characters. Job-site pages are never opened; only API results are read.

## Cost (measured)

One "Find jobs" run: AI about $0.006 (Haiku) plus about $0.08 of search (3 queries, SerpApi and JSearch). At 225 runs a month: **$19.86 a month at Haiku prices**, the largest line besides emails ([../PRICING.md](../PRICING.md)).

## Limits seen in testing

- The AI sometimes sets the location to "Remote" only, which returns listings from abroad; a user setting their cities fixes it.
- Results include job-board names as the "company" (for example Hirist, BeBee); the referral step refuses those.
- "Posted" dates and salaries depend on the source.

## Open

Cheaper search or fewer searches per month. Whether a daily limit of 30 jobs stays.
