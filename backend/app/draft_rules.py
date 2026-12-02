"""The rules for LinkedIn messages and referral emails, and the version of them written by plain code (no AI).

The rules come from docs/evidence/REFERRAL_MESSAGES_2026-12-02.md (R1 to R10). The same RULES text is given to the AI version
(draft_llm.py), and `check()` tests the output of either version against the same limits, so the two can be compared.
Nothing here is sent anywhere: the user sends every message themselves.
"""
import re

NOTE_LIMIT = 200          # R1: LinkedIn's limit for a connection note
FOLLOWUP_WORDS = 80       # R7
EMAIL_WORDS = 150         # R7: the whole email, including the two lines to paste
REMIND_AFTER_DAYS = 5     # R10

RULES = f"""Rules for the drafts (each comes from the evidence file docs/evidence/REFERRAL_MESSAGES_2026-12-02.md):
R1  A LinkedIn connection note is at most {NOTE_LIMIT} characters, counting spaces, and does NOT ask for the referral yet. The ask goes in the message sent after they accept.
R2  First line, use the first that is true: (1) already connected: say so; (2) same school as the person (the person's "education" matches the user's school): say so;
    (3) an engineer or other team member: one result from the resume, with its number if it has one; (4) a recruiter or HR person: the role and the user's fit.
R3  Name the exact role and the company. Give the job link. Give the job ID only if the job post shows one.
R4  Fit in one or two lines, from the resume only. Never say the user has experience, skills, numbers or employers that are not in the resume. Never claim the job's requirements as the user's.
R5  Ask directly, then give an easy way to say no ("No problem at all if it isn't a good time").
R6  Make it easy to act on: say the resume is attached (email) or can be sent (LinkedIn), and in the email give two lines the person can paste into the referral form.
R7  Email: subject names the role; the whole email is at most {EMAIL_WORDS} words. LinkedIn message after they accept: at most {FOLLOWUP_WORDS} words. One email per job, to the person given.
R8  Different ask by person. Recruiter or HR: ask them to consider the profile or say who handles the role. Team member: ask for a referral or a short chat. Manager, or someone in an unrelated team: ask them to point to the right person. Already connected: ask them to refer the user.
R9  Say "I've applied" only when the input says applied is true. Do not open with "hope you're well" or "I hope this finds you". Do not mention referral bonuses. No emojis.
R10 Also write one short reminder (under 50 words) to send after {REMIND_AFTER_DAYS} days if there is no reply.
Write plainly, as the user would. The user's resume is the only source of facts about them."""

TITLES = {"mr", "mrs", "ms", "dr", "prof", "er", "ca", "shri", "smt"}
PAST_IRREGULAR = {"built", "led", "wrote", "ran", "drove", "cut", "grew", "set", "made", "took", "won", "oversaw"}
PRESENT = {"design", "build", "lead", "own", "architect", "develop", "manage", "drive", "create", "run", "maintain", "deliver"}
# "improving processing efficiency by 45%" -> "improved processing efficiency by 45%"
PAST_OF = {"improving": "improved", "reducing": "reduced", "increasing": "increased", "boosting": "boosted", "lifting": "lifted",
           "saving": "saved", "cutting": "cut", "lowering": "lowered", "accelerating": "accelerated", "enhancing": "enhanced",
           "speeding": "sped", "growing": "grew", "scaling": "scaled", "driving": "drove"}
RESULT_VERBS = r"(?:improv|reduc|increas|boost|lift|sav|cut|lower|accelerat|enhanc|speed|grew|grow|scal|drov|drive|shorten|halv|doubl|tripl)\w*"
GENERIC_SCHOOL_WORDS = {"university", "college", "institute", "school", "of", "the", "and", "technology", "technological", "engineering",
                        "management", "sciences", "science", "studies", "national", "indian", "for", "in", "at", "autonomous", "deemed", "pvt", "ltd"}


# ---------------------------------------------------------------- small helpers
def first_name(raw: str) -> str:
    s = re.sub(r"\([^)]*\)", " ", raw or "")
    s = re.split(r"[,|•]| [-–] ", s)[0]
    words = [w.strip(".'-") for w in re.sub(r"\.(?=\S)", ". ", s).split()]
    words = [w for w in words if len(w) > 1 and w.lower() not in TITLES]
    if not words:
        return ""
    return words[0].title() if words[0].islower() or words[0].isupper() else words[0]


def short_title(title: str) -> str:
    """'Senior Designer (AI) | 6-Month Contract | Remote' -> 'Senior Designer'."""
    t = re.split(r"\s*[|(–—]|\s+-\s+|\s*,\s*", (title or "").strip())[0].strip()
    return re.sub(r"\s+", " ", t) or "open"


def article(word: str) -> str:
    return "a" if re.match(r"(?i)(ui|ux|us|uni)", word) else "an" if re.match(r"(?i)[aeiou]", word) else "a"


def listed(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""


def _in(term: str, text: str) -> int:
    return len(re.findall(r"(?<![\w])" + re.escape(term) + r"(?![\w])", text, re.I))


def clean_link(url: str) -> str:
    """Drops tracking parts (utm_...) from the job link; the rest of the address is kept."""
    if "?" not in (url or ""):
        return url or ""
    base, query = url.split("?", 1)
    keep = [q for q in query.split("&") if q and not q.lower().startswith(("utm_", "trk", "refid", "src="))]
    return base + ("?" + "&".join(keep) if keep else "")


def job_id(job: dict) -> str:
    m = re.search(r"\b(?:job|req(?:uisition)?|requisition)\s*(?:id|no\.?|number|#)\s*[:#-]?\s*([A-Za-z]{0,4}-?\d[\w-]{2,15})",
                  f"{job.get('title') or ''} {job.get('description') or ''}", re.I)
    return m.group(1) if m else ""


def user_name(profile: dict) -> str:
    n = (profile.get("name") or "").strip()
    return n.title() if n.isupper() or n.islower() else n


# ---------------------------------------------------------------- facts taken from the profile and the job
def matched_skills(profile: dict, job: dict) -> list[str]:
    """The user's own skills that the job post names. Skills in the job title first, then the most mentioned."""
    title, text = job.get("title") or "", f"{job.get('title') or ''}\n{job.get('description') or ''}"
    found: dict[str, tuple] = {}
    for group in profile.get("skills") or []:
        for item in group.get("items") or []:
            term = re.sub(r"\s*\([^)]*\)", "", item).strip()
            n = _in(term, text) if len(term) > 1 else 0
            if n and term.lower() not in {k.lower() for k in found}:
                found[term] = (_in(term, title) > 0, n, len(term))
    ranked = sorted(found, key=lambda k: found[k], reverse=True)
    return [k for i, k in enumerate(ranked) if not any(k.lower() in other.lower() for other in ranked[:i])]


def current_role(profile: dict) -> str:
    jobs = profile.get("experience") or []
    title = (jobs[0].get("title") if jobs else "") or profile.get("headline") or "professional"
    return short_title(title.split(" / ")[0])


def _org(role: dict) -> str:
    return re.sub(r"\s*\([^)]*\)", "", (role.get("org") or "").split(" – ")[0]).strip()


def best_bullet(profile: dict, skills: list[str], max_words: int = 35) -> tuple[str, str, str]:
    """(org, bullet text, 'past' or 'present') of the resume bullet closest to the job, or ('', '', '')."""
    best = (0, ("", "", ""))
    for rank, role in enumerate(profile.get("experience") or []):
        org = _org(role)
        for bullet in role.get("bullets") or []:
            text = bullet.strip().rstrip(".")
            words = text.split()
            if not org or not words or len(words) > max_words:
                continue
            verb = words[0].lower()
            past = verb.endswith("ed") or verb in PAST_IRREGULAR
            if not (past or (rank == 0 and verb in PRESENT)):
                continue
            score = 3 * sum(1 for s in skills if _in(s, text)) + 3 * bool(re.search(r"\d+\s*%|\b\d+\b", text)) + max(0, 3 - rank)
            if score > best[0]:
                best = (score, (org, text, "past" if past else "present"))
    return best[1]


def proof_sentence(profile: dict, skills: list[str], max_words: int = 30) -> str:
    """The best bullet as a first-person sentence, facts unchanged: 'At Acme, I built ...'."""
    org, text, _ = best_bullet(profile, skills, max_words)
    if not text:
        return ""
    first, _, rest = text.partition(" ")
    return f"At {org}, I {first[0].lower() + first[1:]} {rest}.".replace("  ", " ")


def short_result(profile: dict, skills: list[str]) -> str:
    """A very short first-person result with its number: 'improved processing efficiency by 45% at Acme'. '' when no bullet has one."""
    best = (0, "")
    for rank, role in enumerate(profile.get("experience") or []):
        org = _org(role)
        for bullet in role.get("bullets") or []:
            # from the result verb to the next comma, full stop or linking word: "cut task time by 20% on Portal A and Portal B"
            for m in re.finditer(r"(\b" + RESULT_VERBS + r"\s[^,;.]*?\d+(?:\.\d+)?\s*%[^,;.]*?)(?=\s(?:through|via|with|using|while|by\s+(?:using|adding))\b|[,;.]|$)",
                                 bullet, re.I):
                clause = m.group(1).strip()
                head, _, tail = clause.partition(" ")
                clause = f"{PAST_OF.get(head.lower(), head.lower())} {tail}"
                score = 3 * sum(1 for s in skills if _in(s, bullet)) + max(0, 3 - rank)
                if org and score > best[0] and len(clause) <= 75:
                    best = (score, f"{clause} at {org}")
    return best[1]


def _school_words(name: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{2,}", (name or "").lower()) if w not in GENERIC_SCHOOL_WORDS}


def shared_school(profile: dict, person: dict) -> str:
    """The user's school if the person's listed school is the same one, else ''. Compares the distinctive words ('osmania', 'anna')."""
    theirs = _school_words(person.get("education"))
    if not theirs:
        return ""
    for e in profile.get("education") or []:
        mine = _school_words(e.get("school"))
        shared = mine & theirs
        if shared and len(shared) >= min(2, len(mine), len(theirs)):
            return re.split(r"[,(]", e.get("school") or "")[0].strip()
    return ""


def audience(person: dict) -> str:
    role = (person.get("role") or "").lower()
    if person.get("known"):
        return "known"
    if re.search(r"recruit|talent|\bhr\b|human resource|hiring|people (partner|operations)", role):
        return "recruiter"
    if re.search(r"\b(manager|head|director|lead|vp|principal)\b|payroll|finance|account|sales|admin", role):
        return "senior"  # a manager, or someone outside the team: ask to be pointed to the right person
    return "peer"


ASK = {"recruiter": "Could you consider my profile, or tell me who is handling this role?",
       "peer": "Would you be open to referring me, or to a 10-minute chat about the team?",
       "senior": "Would you have 10 minutes, or could you point me to the right person?",
       "known": "Would you be open to referring me for it?"}
OUT = "No problem at all if it isn't a good time."


def hook_kind(profile: dict, person: dict, skills: list[str]) -> str:
    """Which first line R2 picks for this person: known, school, proof or fit."""
    kind = audience(person)
    if kind == "known":
        return "known"
    if shared_school(profile, person):
        return "school"
    if kind == "recruiter" or kind == "senior":
        return "fit"
    return "proof" if short_result(profile, skills) else "fit"


def fits(options: list[str], limit: int) -> str:
    """The first version that is within the limit; the last is always short."""
    return next((o for o in options if len(o) <= limit), options[-1][:limit])


def trimmed(parts: list[str], droppable: list[int], limit: int) -> str:
    """Join the parts; while over the word limit, leave out the least important ones in the order given."""
    keep = dict(enumerate(parts))
    text = " ".join(p for p in keep.values() if p)
    for i in droppable:
        if len(text.split()) <= limit:
            break
        keep.pop(i, None)
        text = " ".join(p for p in keep.values() if p)
    return text


# ---------------------------------------------------------------- the code version
def linkedin(profile: dict, job: dict, person: dict, applied: bool = False) -> dict:
    """{'name', 'note', 'followup', 'reminder', 'hook'} for one person. The note is empty for people the user is already connected with."""
    n, company, title = first_name(person.get("name")), job.get("company") or "the company", short_title(job.get("title"))
    skills, me, years = matched_skills(profile, job), current_role(profile), profile.get("years_experience")
    who = f"{article(me)} {me}" + (f" with {years}+ years" if years else "")
    hi = f"Hi {n}, " if n else "Hi, "
    kind, school = hook_kind(profile, person, skills), shared_school(profile, person)
    result = short_result(profile, skills)
    role_line = f"{company}'s {title} role" + (f" needs {listed(skills[:2])}." if skills else ".")
    if kind == "known":
        note = ""
    elif kind == "school":
        note = fits([f"{hi}fellow {school} alum here. I'm {who} and I'm interested in the {title} role at {company}. Could I ask you about it?",
                     f"{hi}fellow {school} alum here, interested in the {title} role at {company}. Could I ask you about it?",
                     f"{hi}fellow {school} alum here. Could I ask you about {company}?"], NOTE_LIMIT)
    elif kind == "proof":
        note = fits([f"{hi}I {result}. {role_line} May I ask you about it?", f"{hi}I {result}. I'm interested in {company}'s {title} role. May I ask you about it?",
                     f"{hi}I'm {who}, interested in {company}'s {title} role. May I ask you about it?", f"{hi}I'm interested in {company}'s {title} role. May I ask you about it?"],
                    NOTE_LIMIT)
    else:
        fit = f"I'm {who}" + (f", working with {listed(skills[:3])}" if skills else "")
        note = fits([f"{hi}{fit}, interested in the {title} opening at {company}. May I send my resume?",
                     f"{hi}I'm {who}, interested in the {title} opening at {company}. May I send my resume?",
                     f"{hi}I'm interested in the {title} opening at {company}. May I send my resume?"], NOTE_LIMIT)
    link, jid = clean_link(job.get("link") or ""), job_id(job)
    opening = {"known": f"Hi {n}, since we're already connected, I wanted to ask you directly.".replace("Hi ,", "Hi,"),
               "school": f"Thanks for connecting, {n}. Good to meet a fellow {school} alum.", "proof": f"Thanks for connecting, {n}.", "fit": f"Thanks for connecting, {n}."}[kind].replace(", .", ".")
    intent = (f"I've applied for the {title} role at {company}" if applied else f"I'm interested in the {title} role at {company}") + \
             (f" (job ID {jid})" if jid else "") + (f":\n{link}\n" if link else ".")  # the link on its own line
    # the short result with its number reads better than the whole resume bullet; the bullet is the fallback
    proof = ((f"I {result}." if result else proof_sentence(profile, skills, 28)) if kind in ("proof", "known", "school") else "")
    seen = seen_line(person, company) if audience(person) == "peer" and kind != "school" else ""
    follow = trimmed([opening, seen, intent, "" if proof else f"I'm {who}.", proof, ASK[audience(person)], "Happy to send my resume. " + OUT],
                     [3, 1, 4], FOLLOWUP_WORDS).replace("\n ", "\n")  # too long: leave out the fit line, then what I saw of them, then the proof
    remind = f"Hi {n}, a quick reminder about the {title} role at {company}. I can send my resume and two lines you could paste into the referral form. Thanks either way.".replace("Hi ,", "Hi,")
    return {"name": person.get("name"), "note": note, "followup": follow, "reminder": remind, "hook": kind}


def seen_line(person: dict, company: str) -> str:
    """'I saw you're a UX Designer at Acme.' from the role the search result showed; '' when there is none."""
    role = (person.get("role") or "").strip()
    return f"I saw you're {article(role)} {role} at {company}." if role and len(role) <= 40 else ""


def subject_line(n: str, title: str, jid: str) -> str:
    """The person's first name in the subject (reply rate 22.1% against 14.4% in the noon.ai data), within 9 words."""
    options = [f"{n}, referral request: {title} role" + (f" (ID {jid})" if jid else ""), f"{n}, referral request: {title} role",
               f"Referral request: {title} role"] if n else [f"Referral request: {title} role" + (f" (ID {jid})" if jid else ""), f"Referral request: {title} role"]
    return next((o for o in options if len(o.split()) <= 9), " ".join(options[-1].split()[:9]))


def blurb(profile: dict, job: dict, skills: list[str]) -> str:
    """Two lines the referrer can paste into the referral form. No pronouns, so it is correct for anyone."""
    me, years, org = current_role(profile), profile.get("years_experience"), _org((profile.get("experience") or [{}])[0])
    a = f"{user_name(profile)}: {me}" + (f", {years}+ years" if years else "") + (f". Works with {listed(skills[:3])}." if skills else ".")
    result = short_result(profile, skills)
    return a + (f" Result: {result}." if result else "")


def email(profile: dict, job: dict, person: dict, applied: bool = False) -> dict:
    """{'to_name', 'subject', 'body', 'hook'} for the one person chosen for this job."""
    n, company, title = first_name(person.get("name")), job.get("company") or "the company", short_title(job.get("title"))
    skills, me, years = matched_skills(profile, job), current_role(profile), profile.get("years_experience")
    kind, school = hook_kind(profile, person, skills), shared_school(profile, person)
    jid, link, where = job_id(job), clean_link(job.get("link") or ""), (job.get("location") or "").strip()
    subject = subject_line(n, title, jid)
    result = short_result(profile, skills)
    where = "" if where.lower() in ("anywhere", "not listed", "remote") else where
    interest = f"I'm interested in the {title} role at {company}."
    first = {"known": f"Since we're already connected, I wanted to ask you directly. {interest}",
             "school": f"I saw that we're both {school} alumni, so I wanted to ask you directly. {interest}",
             "proof": f"I {result}." + (f" {company}'s {title} role needs {listed(skills[:2])}." if skills else f" {interest}"),
             "fit": f"I'm writing about the {title} opening at {company}" + (f" in {where}." if where else ".")}[kind]
    role_line = " ".join(x for x in (f"Job link: {link}" if link else "", f"(job ID {jid})" if jid else "") if x)
    fit = f"I'm {article(me)} {me}" + (f" with {years}+ years" if years else "") + (f", working with {listed(skills[:4])}." if skills else ".")
    proof = proof_sentence(profile, skills, 35) if kind != "proof" or not result else ""
    applied_line = "I've applied for it too." if applied else ""
    paste = f"Two lines you can paste into the referral form: \"{blurb(profile, job, skills)}\""
    parts = [f"Hi {n or 'there'},", first, role_line, applied_line, fit if kind != "proof" or not result else "", proof, ASK[audience(person)],
             "My resume is attached. " + paste, OUT, "Thanks in advance,\n" + user_name(profile)]
    words = lambda ps: len(" ".join(ps).split())  # noqa: E731
    for i in (5, 4, 3):  # leave out the proof, then the fit, then the applied line if the email is too long
        if words(parts) <= EMAIL_WORDS:
            break
        parts[i] = ""
    return {"to_name": person.get("name"), "subject": subject, "body": "\n\n".join(p for p in parts if p), "hook": kind}


def email_target(people: list[dict]) -> dict:
    """One referral email a job: the person whose address was found, else the first person."""
    return next((p for p in people if p.get("email")), people[0] if people else {"name": "", "role": "Recruiter"})


# ---------------------------------------------------------------- one set of checks for both versions
FALSE_START = re.compile(r"hope (you('re| are)|this finds|all is|things are)|referral bonus|\bbonus\b", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def check(kind: str, d: dict, applied: bool, profile: dict | None = None, job: dict | None = None) -> list[str]:
    """What a draft gets wrong against the rules. kind is 'note', 'followup', 'reminder' or 'email'; d is the draft dict."""
    problems = []
    text = {"note": d.get("note", ""), "followup": d.get("followup", ""), "reminder": d.get("reminder", ""),
            "email": f"{d.get('subject', '')}\n{d.get('body', '')}"}[kind]
    if kind == "note":
        if len(text) > NOTE_LIMIT:
            problems.append(f"note is {len(text)} characters (limit {NOTE_LIMIT})")
        if re.search(r"\b(refer me|referral|refer you)\b", text, re.I):
            problems.append("the note asks for a referral (R1)")
    if kind == "followup" and len(text.split()) > FOLLOWUP_WORDS:
        problems.append(f"follow-up is {len(text.split())} words (limit {FOLLOWUP_WORDS})")
    if kind == "reminder" and len(text.split()) > 50:
        problems.append(f"reminder is {len(text.split())} words (limit 50)")
    if kind == "email":
        if len(d.get("body", "").split()) > EMAIL_WORDS:
            problems.append(f"email is {len(d.get('body', '').split())} words (limit {EMAIL_WORDS})")
        if job and clean_link(job.get("link") or "") and clean_link(job["link"]).split("?")[0] not in text:
            problems.append("job link missing (R3)")
        if not re.search(r"no (problem|worries)|totally understand|completely understand|understand if", text, re.I):
            problems.append("no easy way to decline (R5)")
        if not re.search(r"attached", text, re.I):
            problems.append("does not say the resume is attached (R6)")
    if text and not applied and re.search(r"I(?:'ve| have) applied|I applied", text, re.I):
        problems.append("says the user applied, but they have not (R9)")
    if FALSE_START.search(text):
        problems.append("opens with 'hope you're well' or mentions a bonus (R9)")
    if EMOJI.search(text):
        problems.append("emoji (R9)")
    text = re.sub(r"https?://\S+", " ", text)  # words inside the job link are not claims
    if profile and job and text:
        mine = f"{profile.get('summary', '')} " + " ".join(i for g in profile.get("skills") or [] for i in g.get("items") or []) + \
               " ".join(b for e in profile.get("experience") or [] for b in e.get("bullets") or [])
        # the job's distinctive words claimed as the user's: a word in the job title that appears in the draft but nowhere in the resume
        for w in set(re.findall(r"[A-Za-z]{5,}", job.get("title") or "")):
            if w.lower() in text.lower() and w.lower() not in mine.lower() and w.lower() not in (job.get("company") or "").lower() \
                    and w.lower() not in {"senior", "engineer", "developer", "designer", "manager", "applications", "remote", "contract"}:
                problems.append(f"uses '{w}' from the job post, which is not in the resume (R4, check by eye)")
    return problems
