"""Runs the code drafts (draft_rules) and the AI drafts (draft_llm, OpenRouter) on the same cases and checks both against the same rules.

Run inside the api container (it has the keys). The AI part SPENDS MONEY (a few cents); add `run` to make the AI calls:

  docker compose run --rm -T -v "C:/Projects/JobsQ/tools:/tools" -v "C:/Projects/JobsQ/test-records:/rec" api python /tools/compare_drafts.py [run] [REPEATS]

Cases are /rec/raw/drafts/case_*.json: {"applied", "profile", "resume_text", "job", "people"} (real resumes: private, never committed).
Writes /rec/raw/drafts/llm_runs.jsonl (every AI call: tokens, cost) and prints the comparison.
"""
import glob
import json
import os
import sys

sys.path.insert(0, "/app")
from app import draft_llm, draft_rules as rules  # noqa: E402

REC = "/rec/raw/drafts"
RUN = "run" in sys.argv[1:]
REPEATS = int(next((a for a in sys.argv[1:] if a.isdigit()), "1"))


def show(label: str, d: dict, applied: bool, profile: dict, job: dict, kinds: list[str]) -> list[str]:
    problems = []
    for k in kinds:
        problems += [f"{k}: {p}" for p in rules.check(k, d, applied, profile, job)]
    return problems


def main() -> None:
    out_path = os.path.join(REC, "llm_runs.jsonl")
    for path in sorted(glob.glob(os.path.join(REC, "case_*.json"))):
        case = json.load(open(path, encoding="utf-8"))
        profile, job, people, applied, resume = case["profile"], case["job"], case["people"], bool(case.get("applied")), case.get("resume_text", "")
        label = os.path.basename(path)[5:-5]
        print(f"\n\n# CASE {label}: {job.get('company')} | {job.get('title')} | applied={applied}")
        print("\n## CODE")
        total = {"code": [], "llm": []}
        for p in people:
            m = rules.linkedin(profile, job, p, applied)
            probs = show(label, m, applied, profile, job, ["note", "followup", "reminder"] if m["note"] else ["followup", "reminder"])
            total["code"] += probs
            print(f"\n[{p['name']} | {p.get('role') or 'role not shown'} | hook: {m['hook']}]")
            print(f"NOTE ({len(m['note'])}): {m['note'] or '(already connected: none)'}\nFOLLOW-UP ({len(m['followup'].split())} words): {m['followup']}\nREMINDER: {m['reminder']}")
            print("checks:", probs or "all pass")
        target = rules.email_target(people)
        e = rules.email(profile, job, target, applied)
        probs = show(label, e, applied, profile, job, ["email"])
        total["code"] += probs
        print(f"\n[EMAIL to {target['name']} | hook: {e['hook']}]\nSUBJECT: {e['subject']}\n{e['body']}\n({len(e['body'].split())} words) checks:", probs or "all pass")
        if not RUN:
            continue
        for rep in range(1, REPEATS + 1):
            print(f"\n## AI (run {rep}, model {draft_llm.config.DRAFT_MODEL})")
            li, u1 = draft_llm.linkedin(resume, job, people, applied)
            em, u2 = draft_llm.email(resume, job, target, applied)
            for who, usage in (("linkedin", u1), ("email", u2)):
                with open(out_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"case": label, "run": rep, "step": who, **usage}) + "\n")
            for m in li:
                probs = show(label, m, applied, profile, job, ["note", "followup", "reminder"] if m.get("note") else ["followup", "reminder"])
                total["llm"] += probs
                print(f"\n[{m.get('name')}]\nNOTE ({len(m.get('note', ''))}): {m.get('note') or '(none)'}\nFOLLOW-UP ({len((m.get('followup') or '').split())} words): {m.get('followup')}\nREMINDER: {m.get('reminder')}")
                print("checks:", probs or "all pass")
            probs = show(label, em, applied, profile, job, ["email"])
            total["llm"] += probs
            print(f"\n[EMAIL to {em.get('to_name')}]\nSUBJECT: {em.get('subject')}\n{em.get('body')}\n({len((em.get('body') or '').split())} words) checks:", probs or "all pass")
            print(f"\nUSAGE linkedin: {u1}\nUSAGE email:    {u2}")
        print(f"\nCASE {label} rule problems: code {len(total['code'])}, AI {len(total['llm'])} (over {REPEATS} AI run(s))")


main()
