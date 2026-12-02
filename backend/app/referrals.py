"""Finding people who could refer the user, as plain code (no AI):
one web search (Serper, Firecrawl or SerpApi) for profiles at the company, keep only results that show the person works there,
then an email finder (Hunter, or Enrich.so), one person after another until one email is found. LinkedIn pages are never opened; only the search results are read.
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


def education_of(row: dict) -> str:
    """The school a search result lists ('... · Education: Anna University · Location: ...'), or ''. Used to open with a shared school."""
    m = re.search(r"Education: ([^·\n]+?)(?:\s·|\s\.\.\.|$)", row.get("snippet") or "")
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
            "employer": employer_of(row), "education": education_of(row)}


# ---------------------------------------------------------------- location: someone in another country can't refer for this job
INDIA = re.compile(r"\b(india|bengaluru|bangalore|pune|hyderabad|chennai|mumbai|delhi|gurugram|gurgaon|noida|kolkata|ahmedabad|kochi|coimbatore|"
                   r"jaipur|indore|vadodara|nagpur|chandigarh|mysuru|trivandrum|thiruvananthapuram|karnataka|maharashtra|kerala|tamil nadu|telangana|"
                   r"gujarat|haryana|uttar pradesh|andhra pradesh|punjab|rajasthan|madhya pradesh|odisha|goa|west bengal)\b", re.I)
SAME_CITY = [("bengaluru", "bangalore"), ("gurugram", "gurgaon"), ("mumbai", "bombay"), ("chennai", "madras"), ("kochi", "cochin")]


def city_of(location: str | None) -> str:
    first = (location or "").split(",")[0].strip()
    return "" if first.lower() in ("", "india", "remote", "anywhere") else first


def in_city(place: str | None, location: str | None) -> bool:
    city = city_of(location).lower()
    if not city:
        return False
    names = next((group for group in SAME_CITY if city in group), (city,))
    return any(name in (place or "").lower() for name in names)


def abroad(place: str | None, location: str | None) -> bool:
    """True when the job is in India and the profile names a place that isn't. An unknown place is not 'abroad'."""
    here = INDIA.search(location or "") is not None
    return bool(place) and here and INDIA.search(place) is None


def choose(people: list[dict], job: dict, ask: str = "") -> list[dict]:
    """Up to three: proof of a current role first, then the job's city; mostly colleagues in the same work, plus a recruiter."""
    _, words = family(job.get("title"))
    people = [p for p in people if not abroad(p.get("place"), job.get("location"))]
    same_work = lambda p: any(w in (p.get("role") or "").lower() for w in words) or bool(RECRUITER.search(p.get("role") or ""))
    rank = lambda p: (bool(EXECUTIVE.search(p.get("role") or "")), not same_work(p), p["evidence"] != "current", not in_city(p.get("place"), job.get("location")), not p.get("place"))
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


def search_profiles(company: str, title: str | None, location: str | None = None) -> list[dict]:
    """Two plain searches near the job: colleagues in its line of work, and recruiters. One role word each worked far better
    than a list joined by OR. Without a place, a global company mostly returns people abroad; if the city gives too few,
    the same two searches run for the whole country."""
    name = family(title)[0]
    word = {"engineering": "engineer", "data": "engineer", "design": "designer"}.get(name, name)
    base = f'site:linkedin.com/in "{search_name(company)}"'
    indian = INDIA.search(location or "") is not None
    near = city_of(location) or ("India" if indian else "")
    rows = google(f"{base} {word} {near}".strip()) + google(f"{base} recruiter {near}".strip())
    local = {r.get("link") for r in rows if (p := person_from(r, company)) and not abroad(p["place"], location)}
    if indian and near != "India" and len(local) < PEOPLE:
        rows += google(f"{base} {word} India") + google(f"{base} recruiter India")
    return rows


def root_domain(url: str | None) -> str:
    """'https://in.acme.co.in/about' -> 'acme.co.in': staff addresses use the root domain, not a sub-site."""
    parts = website_domain(url).split(".")
    if len(parts) < 2:
        return ""
    two_part = {"co.in", "net.in", "org.in", "co.uk", "com.au", "co.nz", "com.sg", "co.za", "com.br"}
    keep = 3 if ".".join(parts[-2:]) in two_part and len(parts) > 2 else 2
    return ".".join(parts[-keep:])


def known_addresses(domain: str) -> int:
    """How many addresses Hunter knows on a domain. Free to ask, and shows which site staff mail is really on."""
    if not config.HUNTER_KEY:
        return 0
    try:
        r = httpx.get("https://api.hunter.io/v2/email-count", params={"domain": domain, "api_key": config.HUNTER_KEY}, timeout=20)
        return int((r.json().get("data") or {}).get("total") or 0)
    except (httpx.HTTPError, ValueError):
        return 0


def find_domain(company: str) -> str:
    """The company's mail domain, from one search; only a domain that matches the company's name is trusted. Of several,
    the one with the most known staff addresses wins (persistent.com, not persistentsystems.com); with no counts, an
    exact name on .com is preferred (amazon.com, not amazon.in)."""
    key = core(company)
    full = norm(search_name(company))
    for query in (f'"{search_name(company)}" official website', search_name(company)):
        found = []
        for r in google(query):
            domain = root_domain(r.get("link"))
            label = norm(domain.split(".")[0])
            if len(label) >= 4 and (label.startswith(key) or key.startswith(label)):
                found.append((label not in (key, full), not domain.endswith(".com"), len(found), domain))
        if found:
            ranked = [d for *_, d in sorted(found)]
            unique = list(dict.fromkeys(ranked))[:4]
            counts = {d: known_addresses(d) for d in unique}
            return max(unique, key=lambda d: counts[d])  # ties keep the order above
    return ""


def split_name(name: str) -> tuple[str, str]:
    """'Dr.Preety Kumari, PMP' -> ('Preety', 'Kumari'). Initials are dropped: they make a wrong address."""
    s = re.split(r"[,|(]", re.sub(r"\b(dr|mr|mrs|ms|prof)\.\s*", " ", name or "", flags=re.I))[0]
    words = [w.strip(".'-") for w in s.split()]
    words = [w for w in words if len(w) > 1 and not re.fullmatch(r"(?:[^\W\d_]\.)+[^\W\d_]?", w)]
    return (words[0], words[-1]) if len(words) > 1 else ("", "")


def email_ready() -> bool:
    return bool(config.ENRICH_KEY if config.EMAIL_PROVIDER == "enrich" else config.HUNTER_KEY)


def _enrich(name: str, domain: str) -> dict:
    """Enrich.so: 10 credits an email, nothing when not found. It needs the website and a first and last name."""
    first, last = split_name(name)
    if not (domain and first and last):
        return {}
    r = httpx.post("https://dev.enrich.so/api/v3/email-finder", headers={"x-api-key": config.ENRICH_KEY},
                   json={"firstName": first, "lastName": last, "domain": domain}, timeout=60)
    if r.status_code in (400, 404):
        return {}
    r.raise_for_status()
    d = r.json().get("data") or {}
    if not d.get("found") or not d.get("email") or d.get("confidence") == "low":
        return {}
    return {"email": d["email"], "score": d.get("confidence"), "verified": not d.get("isCatchAll")}


def find_email(name: str, company: str, domain: str) -> dict:
    """{'email','score','verified'} or {} when none. Raises when the service itself fails, so that isn't saved as 'none'."""
    if config.EMAIL_PROVIDER == "enrich":
        return _enrich(name, domain)
    return _hunter(name, company, domain)


def _hunter(name: str, company: str, domain: str) -> dict:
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
    key = f"{core(company)}|{family(job.get('title'))[0]}|{city_of(job.get('location')).lower()}"
    row = db.one("select people from referral_searches where key = %s and fetched_at > now() - make_interval(days => %s)", (key, KEEP_DAYS))
    if row:
        found = row["people"]
    else:
        found = list({p["linkedin"]: p for r in search_profiles(company, job.get("title"), job.get("location")) if (p := person_from(r, company))}.values())
    domain = root_domain(job.get("company_website"))
    people, note = choose(found, job, ask), ""
    # One email per job: try the people in order and stop at the first email. A miss costs nothing, so the next person is
    # tried; no further search for people is made.
    for p in people:
        if not email_ready() or any(x.get("mail") for x in people):
            break
        if "mail" in p:  # looked up before and not found
            continue
        try:
            if not domain:  # Hunter finds far more with the website than with just the company's name
                domain = find_domain(company)
            p["mail"] = find_email(p["name"], company, domain)
        except (httpx.HTTPError, ValueError, ai.AIError):
            note = "The email service couldn't be used just now (it may be out of credits), so the email is missing."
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
                    "education": p.get("education", ""),
                    "email": mail.get("email", ""), "email_confidence": mail.get("score"), "email_verified": mail.get("verified", False),
                    "email_source": {"enrich": "Enrich.so"}.get(config.EMAIL_PROVIDER, "Hunter"),
                    "why": "Recruiter at the company" if RECRUITER.search(p["role"]) else "Works there, near this role"})
    return out, note
