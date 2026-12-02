# JobsQ documentation

JobsQ is a paid job-hunting service for people in India. Six AI helpers find jobs, tailor the resume, find people who can refer the user, and write the messages. They only draft: the user applies and sends everything.

Status: 2 December 2026. The design documents are **drafts, not approved**. A first working build exists. PDF copies of the main documents are in [pdf/](pdf/).

## Start here (about 10 minutes)

| Read | What it answers |
|---|---|
| [PLAN.md](PLAN.md) | What we are building, who for, where we are, what comes next, what is undecided |
| [PRICING.md](PRICING.md) | What it costs us per user per month, and every vendor price behind it |
| [CURRENT_BUILD.md](CURRENT_BUILD.md) | What the code does today. **It wins over any older wording** |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the parts fit together, in plain words |
| [../README.md](../README.md) | How to run it on your own computer |

## One plan per agent

| Agent | Plan |
|---|---|
| Scout (find jobs) | [agents/scout.md](agents/scout.md) |
| Referrals (find people, one email) | [agents/researcher.md](agents/researcher.md) |
| Resume Tailor | [agents/resume-tailor.md](agents/resume-tailor.md) |
| LinkedIn messages | [agents/linkedin.md](agents/linkedin.md) |
| Referral email | [agents/email.md](agents/email.md) |
| Interview Prep | [agents/interview-prep.md](agents/interview-prep.md) |

The shared rules and how agents are tested: [agents/README.md](agents/README.md).

## Research and evidence

| Document | What it holds |
|---|---|
| [evidence/REFERRAL_MESSAGES_2026-12-02.md](evidence/REFERRAL_MESSAGES_2026-12-02.md) | Why the referral messages are written the way they are: sources, authors, data and what could not be found |
| [evidence/META_AI_IN_WHATSAPP_2026-11-18.md](evidence/META_AI_IN_WHATSAPP_2026-11-18.md) | Meta AI's answer on whether JobsQ may use WhatsApp |

## Detailed design (the V1 target; parts are not built)

| Document | What it holds |
|---|---|
| [PRD.md](PRD.md) | Product requirements: stories, scope, edge cases, open questions |
| [BACKEND.md](BACKEND.md) | Database, API, queues, agent runtime, security, operations |
| [features/](features/) | One specification per feature (registration, billing, limits, channels, tracker, admin and so on) |
| [WHATSAPP_VERIFICATION_PLAN.md](WHATSAPP_VERIFICATION_PLAN.md) | Meta approvals and the week-by-week plan |
| [BACKEND_IMPROVEMENTS.md](BACKEND_IMPROVEMENTS.md) | Suggested backend work, not done |
| [archive/](archive/README.md) | The 18 November decision records, cited by number |

Every detailed document opens with a note saying that what is built is in CURRENT_BUILD.md.

## How these map to the TrunkQ framework

| Step | Template | Where |
|---|---|---|
| Product requirements | C1 | [PRD.md](PRD.md) (draft) |
| Engineering requirements | C1A | Tables in each feature and agent document; the C1A itself is not written |
| System design, data model | C7, C8 | [ARCHITECTURE.md](ARCHITECTURE.md), [BACKEND.md](BACKEND.md) (draft input) |
| Agent spec and eval plan | D1, D3 | [agents/](agents/) |
| Task sheet | A10 | [WHATSAPP_VERIFICATION_PLAN.md §7](WHATSAPP_VERIFICATION_PLAN.md#7-task-sheet-tra-trs-template-a10) |
| Build task plan | C9 | Not written; follows design approval |

## Making a PDF

```bash
node tools/md-to-pdf.mjs docs/PLAN.md docs/pdf/PLAN.pdf "Dec 2, 2026" "@Abdul Ahad" "Owner: Abdul Muqtadir (CTO)" "Draft v0.2"
```

PLAN.pdf and PRICING.pdf are different: they are one-page summaries made from `docs/pdf/src/*.html` (print them with Chrome), and the full text stays in PLAN.md and PRICING.md. Needs Chrome or Edge installed. Diagrams in these documents are plain text so they print correctly.
