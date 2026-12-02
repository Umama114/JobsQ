# Agent: Interview Prep

Status: built; **planned to be left out of V1**; 2 December 2026. Code: `backend/app/agents.py` (`prep`). Started by **I've been shortlisted**.

## Job

When a company shortlists the user, find real interview experiences for that company and a similar role and turn them into a plan.

## How it works

One AI call **with web search**. It looks at public interview experiences (GeeksforGeeks, LeetCode Discuss, Reddit, blogs, the company's hiring page; Glassdoor and AmbitionBox from search snippets only), prefers the last 2 years, and writes: the interview process with links, topics ranked, up to 10 likely questions (each marked "asked before" with its link, or "likely"), the user's gaps against the job, and a plan by day. It must not present general advice as company-specific. The job's status then becomes **Interviewing**.

## Cost (measured, 25 Nov, Haiku)

About **$0.074 a run** (5 runs; 4 to 6 web searches each). It was the single most expensive step: $66.51 of the $158.80 monthly figure in the first full test.

## Why it is planned to be left out

Cost, and the team's decision that it is not part of the first version. The button and code stay until that is confirmed ([PLAN.md](../PLAN.md)).

## Not tested live

Quality of the questions against what companies really asked.
