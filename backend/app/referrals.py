"""Finding people who could refer the user, as plain code (no AI):
one web search (Serper, Firecrawl or SerpApi) for profiles at the company, keep only results that show the person works there,
then Hunter's Email Finder for each one. LinkedIn pages are never opened; only the search results are read.
Results are saved per company for 30 days, so the next job or user at the same company costs nothing."""
import json
import re
import httpx
from . import ai, config, db, websearch

KEEP_DAYS = 30
PEOPLE = 3
MIN_EMAIL_SCORE = 70  # a test address scored 58 turned out not to exist
MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{4}"
LEGAL = r"\b(pvt|private|ltd|limited|inc|llc|llp)\b\.?"
RECRUITER = re.compile(r"recruit|talent|\bhr\b|human resource|people (partner|operations)", re.I)
EXECUTIVE = re.compile(r"\b(president|chief|founder|owner|ceo|coo|cto|cfo|managing director)\b", re.I)  # unlikely to answer
POOR_REFERRER = re.compile(r"\b(intern|internship|trainee|student|pursuing|fresher|ex-employee)\b", re.I)
# job title -> (words to search for, how a colleague in the same line of work describes themselves)
FAMILIES = [
    ("design", r"design|\bux\b|\bui\b", ["designer"]),
    ("data", r"\bdata\b|machine learning|\bml\b|\bai\b|analyst|analytics", ["data", "engineer", "developer"]),
    ("product", r"product (manager|owner)", ["product manager"]),
    ("marketing", r"marketing|seo|content", ["marketing"]),
    ("sales", r"sales|business development", ["sales"]),
    ("engineering", r"", ["engineer", "developer"]),
]


def norm(s: str | None) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def core(company: str | None) -> str:
    """'AB Infotech Solutions Pvt. Ltd.' -> 'abinfotech': what an employer's name must start with."""
    s = re.sub(r"[^a-z0-9 ]+", " ", (company or "").lower())
    s = re.sub(r"\b(the|pvt|private|ltd|limited|inc|llc|llp|corp|corporation|co|company|technologies|technology|solutions|software|services|india|global|group)\b", " ", s)
    return re.sub(r"\s+", "", s)


def search_name(company: str) -> str:
    s = re.sub(r"\([^)]*\)", " ", company)
    s = re.sub(LEGAL, " ", s, flags=re.I)
    return re.sub(r"\s+", " ", s).strip(" ,.-|")


def is_job_board(company: str | None) -> bool:
    """Listing sites and hidden employers: nobody there can refer anyone to the real job."""
    n = norm(company)
    return "jobs" in n or "confidential" in n or n in {"naukri", "indeed", "shine", "foundit", "instahyre", "cutshort", "wellfound", "jobgether", "linkedin"}


def family(title: str | None) -> tuple[str, list[str]]:
    for name, pattern, words in FAMILIES:
        if re.search(pattern, title or "", re.I):
            return name, words
    return "engineering", ["engineer", "developer"]


# ---------------------------------------------------------------- reading one search result
def _extensions(row: dict) -> list[str]:
    return (((row.get("rich_snippet") or {}).get("top") or {}).get("extensions")) or []


def evidence(row: dict, company: str) -> str | None:
    """'current' = a dated role there that runs to Present. 'listed' = the profile names it as the employer.
    None = anything weaker, a different employer, or a role that has ended."""
    key = core(company)
    if len(key) < 3:
        return None
    snippet, title = row.get("snippet") or "", row.get("title") or ""
    ext = _extensions(row)
    employer = ext[-1] if len(ext) >= 3 else ""
    listed = re.search(r"Experience: ([^·]+)", snippet)
    listed = listed.group(1) if listed else ""
    ours = lambda s: core(s).startswith(key)
    if (employer and not ours(employer)) or (listed and not ours(listed)):
        return None
    if re.search(r"\b(ex|former|formerly|previously)\b[\s\-–:@]*" + re.escape(search_name(company).split()[0]), title + " " + snippet, re.I):
        return None
    ran = re.finditer(MONTH + r"\s*[-–]\s*(Present|" + MONTH + r")", snippet)
    for m in ran:
        if key in norm(snippet[max(0, m.start() - 110):m.start()]):
            return "current" if m.group(1) == "Present" else None
    if employer or listed:
        return "listed"
    head = re.search(r"(?:\bat\b|@)\s*([^|·•]+)", title)
    if head and ours(head.group(1)):
        return "listed"
    return None


def employer_of(row: dict) -> str:
    ext = _extensions(row)
    listed = re.search(r"Experience: ([^·]+)", row.get("snippet") or "")
    return ext[-1] if len(ext) >= 3 else (listed.group(1).strip() if listed else "")


def place_of(row: dict) -> str:
    ext = _extensions(row)
    if len(ext) >= 3:
        return ext[0]
    m = re.search(r"Location: ([^·.\n]+)", row.get("snippet") or "") or re.search(r"- Present[^.·]*[.·]\s*([A-Z][A-Za-z ]+(?:, [A-Z][A-Za-z ]+){1,2})", row.get("snippet") or "")
    return m.group(1).strip() if m else ""


def shared_name(people: list[dict]) -> bool:
    """True when profiles name different employers that only look alike ('AB Infotech Limited' / 'AB Infotech Solutions')."""
    names = {norm(re.sub(LEGAL + r"|\([^)]*\)|\ba division of\b.*|\btechnologies\b", " ", p.get("employer") or "", flags=re.I)) for p in people}
    return len(names - {""}) > 1


def person_from(row: dict, company: str) -> dict | None:
    how = evidence(row, company)
    link = row.get("link") or ""
    if not how or "/in/" not in link:
        return None
    parts = [x.strip() for x in re.split(r"\s[-–|]\s", (row.get("title") or "").replace("| LinkedIn", "")) if x.strip()]
    if not parts:
        return None
    name = re.sub(r"\([^)]*\)|,.*", "", parts[0])
    name = re.sub(r"[^\w\s.'-]", "", name).strip()
    words = name.split()
    if not 2 <= len(words) <= 4 or len(words[-1].strip(".")) < 2 or core(name).startswith(core(company)):
        return None
    ext = _extensions(row)
    role = ext[1] if len(ext) >= 3 else (parts[1] if len(parts) > 1 else "")
    if core(role).startswith(core(company)):  # the headline was only the company name
        role = parts[1] if len(parts) > 1 and not core(parts[1]).startswith(core(company)) else ""
    role = re.sub(r"\s*(\bat\b|@)\s*.*$|\s*\.\.\.$", "", role).strip()
    if POOR_REFERRER.search(f"{role} {parts[1] if len(parts) > 1 else ''}"):
        return None
    return {"name": name, "role": role, "linkedin": link, "evidence": how, "place": place_of(row),
            "employer": employer_of(row)}


def choose(people: list[dict], job: dict, ask: str = "") -> list[dict]:
    """Up to three: proof of a current role first, then the job's city; mostly colleagues in the same work, plus a recruiter."""
    _, words = family(job.get("title"))
    city = norm((job.get("location") or "").split(",")[0])
    same_work = lambda p: any(w in (p.get("role") or "").lower() for w in words) or bool(RECRUITER.search(p.get("role") or ""))
    rank = lambda p: (bool(EXECUTIVE.search(p.get("role") or "")), not same_work(p), p["evidence"] != "current", not (city and city in norm(p.get("place"))))
    ordered = sorted(people, key=rank)
    recruiters = [p for p in ordered if RECRUITER.search(p.get("role") or "")]
    peers = [p for p in ordered if p not in recruiters]
    first = recruiters[:PEOPLE] if RECRUITER.search(ask or "") else peers[:PEOPLE - 1] + recruiters[:1]
    return (first + [p for p in ordered if p not in first])[:PEOPLE]


# ---------------------------------------------------------------- searching (see websearch.py) and Hunter
def google(query: str) -> list[dict]:
    try:
        return websearch.run(query)[0]
    except websearch.SearchError as e:
        raise ai.AIError(str(e))


def search_profiles(company: str, title: str | None) -> list[dict]:
    """Two plain searches: colleagues in the job's line of work, and recruiters. One role word each worked far better than
    a list joined by OR, which the cheaper services don't follow."""
    name = family(title)[0]
    word = {"engineering": "engineer", "data": "engineer", "design": "designer"}.get(name, name)
    base = f'site:linkedin.com/in "{search_name(company)}"'
    return google(f"{base} {word}") + google(f"{base} recruiter")


def find_domain(company: str) -> str:
    """The company's own website, from one search; only a domain that matches the company's name is trusted."""
    key = core(company)
    for query in (f'"{search_name(company)}" official website', search_name(company)):
        for r in google(query):
            domain = website_domain(r.get("link"))
            parts = domain.split(".")
            label = norm(parts[-3] if len(parts) > 2 and len(parts[-2]) <= 3 else parts[-2]) if len(parts) > 1 else ""
            if len(label) >= 4 and (label.startswith(key) or key.startswith(label)):
                return domain
    return ""


def find_email(name: str, company: str, domain: str) -> dict:
    """{'email','score','verified'} or {} when Hunter has none. Raises when Hunter itself fails, so that isn't saved as 'none'."""
    who = {"domain": domain} if domain else {"company": search_name(company)}
    r = httpx.get("https://api.hunter.io/v2/email-finder", params={"full_name": name, **who, "api_key": config.HUNTER_KEY}, timeout=30)
    if r.status_code == 404 or r.status_code == 400:  # nothing to go on for this person or company
        return {}
    r.raise_for_status()
    d = r.json().get("data") or {}
    email, score = d.get("email"), d.get("score") or 0
    if not email or score < MIN_EMAIL_SCORE:
        return {}
    got = norm(email.split("@")[-1].split(".")[0])
    key = core(company)
    if not domain and not (got.startswith(key[:5]) or key.startswith(got)):  # Hunter matched the name to some other company
        return {}
    return {"email": email, "score": score, "verified": (d.get("verification") or {}).get("status") == "valid"}


def website_domain(url: str | None) -> str:
    m = re.match(r"^(?:https?://)?(?:www\.)?([a-z0-9.-]+\.[a-z]{2,})", (url or "").strip().lower())
    return m.group(1) if m else ""


# ---------------------------------------------------------------- the whole step
def find(job: dict, ask: str = "") -> tuple[list[dict], str]:
    """(people, note). People carry name, role, linkedin, confirmed and, when found, email."""
    company = (job.get("company") or "").strip()
    if len(core(company)) < 3:
        return [], "The job post doesn't name a company clearly enough to search for."
    if is_job_board(company):
        return [], f"{company} looks like a job listing site, not the employer, so nobody there can refer you. Check the post for the real company."
    key = f"{core(company)}|{family(job.get('title'))[0]}"
    row = db.one("select people from referral_searches where key = %s and fetched_at > now() - make_interval(days => %s)", (key, KEEP_DAYS))
    if row:
        found = row["people"]
    else:
        found = list({p["linkedin"]: p for r in search_profiles(company, job.get("title")) if (p := person_from(r, company))}.values())
    domain = website_domain(job.get("company_website"))
    people, note = choose(found, job, ask), ""
    for p in people:
        if "mail" in p or not config.HUNTER_KEY:  # looked up before (found or not)
            continue
        try:
            if not domain:  # Hunter finds far more with the website than with just the company's name
                domain = find_domain(company)
            p["mail"] = find_email(p["name"], company, domain)
        except (httpx.HTTPError, ValueError, ai.AIError):
            note = "Hunter couldn't be used just now (it may be out of credits), so some emails are missing."
            break
    if found:  # an empty result isn't saved, so it is tried again next time
        db.run("insert into referral_searches (key, people) values (%s,%s) on conflict (key) do update set people = excluded.people"
               + ("" if row else ", fetched_at = now()"), (key, json.dumps(found)))
    if shared_name(found):
        note = f"{note} More than one company seems to be called {search_name(company)}, so check each person is at the one that posted this job.".strip()
    out = []
    for p in people:
        mail = p.get("mail") or {}
        out.append({"name": p["name"], "role": p["role"], "linkedin": p["linkedin"], "confirmed": p["evidence"] == "current",
                    "email": mail.get("email", ""), "email_confidence": mail.get("score"), "email_verified": mail.get("verified", False),
                    "why": "Recruiter at the company" if RECRUITER.search(p["role"]) else "Works there, near this role"})
    return out, note
