# Agent: Resume Tailor

Status: built; 2 December 2026. Code: `backend/app/agents.py` (`tailor`), `backend/app/render.py`. Runs when the user picks a job.

## Job

Produce a one-page resume that matches one job, using only the user's real experience, as a PDF.

## How it works

| Step | Who | What |
|---|---|---|
| 1 | AI | Gets the job (title, company, place, salary, link, description first 7,000 characters), the resume text (first 14,000 characters) and any request ("make it shorter"). May reorder, shorten, cut and reword. **May not add** a skill, project, number, title, employer or date that is not in the resume. Aims for 6 to 10 bullets. Returns the resume as structured data, up to 6 "what changed" notes and the job requirements the resume does not meet ("gaps") |
| 2 | Code | Prints the resume to PDF (Gotenberg) and counts the pages |
| 3 | AI, if over one page | One more pass asking for fewer bullets and shorter lines; kept only if it is shorter |
| 4 | Code | Finds numbers in the new resume that are not in the original and warns the user to check them |
| 5 | Code | Saves the PDF as `Name_Company.pdf` and shows what changed, the gaps and the next step |

## Output

A one-page PDF with a preview, a list of changes, honest gaps, and a prompt to find referrals before applying.

## Cost (measured, 7-page resume)

About **$0.005 a job at Haiku prices**, $0.10 at Sonnet, $0.21 at Opus: $4.70, $93.90 and $187.80 a month for 900 jobs ([../PRICING.md](../PRICING.md)).

## Results in testing

Tailored resumes cut unrelated experience and kept the original numbers, and listed real gaps (for example a refinery-industry requirement the resume did not meet).

## Known problems

- **Long resumes are cut off.** Only the first 14,000 characters are read; a 7-page resume is about 22,000, so the tailored version lost education and certifications. Fix: read the whole text, or the structured profile.
- The tailored resume depends on the AI's reading of the resume; a wrong reading is not caught.

## Open

Word (.docx) output. Whether the check that every claim is supported should be a separate step.
