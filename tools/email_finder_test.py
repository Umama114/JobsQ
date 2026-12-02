"""Compares email-finder services on the same people. Run inside the api container (it has the keys):

    docker compose exec -T api python - < tools/email_finder_test.py              # dry run: shows the queries, sends nothing
    docker compose exec -T api python - run < tools/email_finder_test.py          # real run: SPENDS CREDITS

People come from the environment variable PEOPLE_JSON (a list of {name, company, domain, linkedin}), so no real
person's details are kept in this file. Keys are read from .env and never printed.
"""
import json
import os
import re
import sys
import time
import unicodedata

import httpx

ENV = os.environ.get
TITLES = {"mr", "mrs", "ms", "dr", "prof", "er", "ca", "shri", "smt"}
TWO_PART_SUFFIXES = {"co.in", "net.in", "org.in", "co.uk", "com.au", "co.nz", "com.sg", "co.za", "com.br"}


# ---------------------------------------------------------------- cleaning the input (this is what makes the query good)
def clean_name(raw: str) -> tuple[str, str, str]:
    """'Dr. Ravi K. Sharma, PMP (Hiring) 🚀' -> ('Ravi', 'Sharma', 'Ravi Sharma'). Last name '' when only initials are given."""
    s = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", raw or "")
    s = re.sub(r"\b(dr|mr|mrs|ms|prof)\.(?=\S)", " ", s, flags=re.I)  # "Dr.Preety" -> "Preety"
    s = re.split(r"[,|•·/]| [-–] ", s)[0]
    s = "".join(c for c in s if unicodedata.category(c)[0] in "LMZ" or c in "'-.")
    words = [w.strip(".'-") for w in s.split()]
    words = [w for w in words if w and w.lower() not in TITLES]
    long = [w for w in words if len(w) > 1 and not re.fullmatch(r"(?:[^\W\d_]\.)+[^\W\d_]?", w)]  # initials ("B.S") make a wrong address
    if not long:
        return "", "", ""
    first, last = long[0], long[-1] if len(long) > 1 else ""
    return first.title() if first.islower() or first.isupper() else first, \
        last.title() if last.islower() or last.isupper() else last, " ".join(x for x in (first, last) if x)


def root_domain(url: str) -> str:
    """'https://in.acme.co.in/about' -> 'acme.co.in': addresses use the root domain, not a sub-site."""
    host = re.sub(r"^[a-z]+://", "", (url or "").strip().lower()).split("/")[0].split("?")[0]
    parts = [p for p in host.split(".") if p]
    if len(parts) < 2:
        return ""
    keep = 3 if ".".join(parts[-2:]) in TWO_PART_SUFFIXES and len(parts) > 2 else 2
    return ".".join(parts[-keep:])


def linkedin_url(url: str) -> tuple[str, str]:
    """(clean profile URL, handle). Country sub-sites and tracking parts are removed."""
    m = re.search(r"linkedin\.com/in/([^/?#]+)", url or "", re.I)
    return (f"https://www.linkedin.com/in/{m.group(1)}", m.group(1)) if m else ("", "")


def person(p: dict) -> dict:
    first, last, full = clean_name(p.get("name", ""))
    url, handle = linkedin_url(p.get("linkedin", ""))
    return {"first": first, "last": last, "full": full, "company": p.get("company", ""), "domain": root_domain(p.get("domain", "")),
            "url": url, "handle": handle}


def drop_empty(d: dict) -> dict:
    return {k: v for k, v in d.items() if v}


# ---------------------------------------------------------------- one best query per service
# Each returns (method, url, headers, query parameters, JSON body).
def hunter(p):  # website beats company name (tested); the LinkedIn handle pins down the right person
    return ("GET", "https://api.hunter.io/v2/email-finder", {"X-API-KEY": ENV("HUNTER_API_KEY_2", "")},
            drop_empty({"first_name": p["first"], "last_name": p["last"], "domain": p["domain"],
                        "company": "" if p["domain"] else p["company"], "linkedin_handle": p["handle"]}), None)


def skrapp(p):  # its docs: send the domain, and add linkedinUrl when you have it
    return ("GET", "https://api.skrapp.io/api/v3/people/email", {"X-Access-Key": ENV("SKRAPP_KEY", "")},
            drop_empty({"firstName": p["first"], "lastName": p["last"], "domain": p["domain"],
                        "company": "" if p["domain"] else p["company"], "linkedinUrl": p["url"]}), None)


def datagma(p):  # `company` takes a domain or a name; no person-profile input on this call
    return ("GET", "https://gateway.datagma.net/api/ingress/v8/findEmail", {},
            drop_empty({"apiId": ENV("DATAGMA_KEY", ""), "fullName": p["full"], "firstName": p["first"], "lastName": p["last"],
                        "company": p["domain"] or p["company"]}), None)


def enrich(p):  # all three fields are required
    return ("POST", "https://dev.enrich.so/api/v3/email-finder", {"x-api-key": ENV("ENRICH_KEY", "")}, None,
            {"firstName": p["first"], "lastName": p["last"], "domain": p["domain"]})


def tomba(p):
    return ("GET", "https://api.tomba.io/v1/email-finder", {"X-Tomba-Key": ENV("TOMBA_KEY", ""), "X-Tomba-Secret": ENV("TOMBA_SECRET", "")},
            drop_empty({"first_name": p["first"], "last_name": p["last"], "domain": p["domain"],
                        "company": "" if p["domain"] else p["company"]}), None)


def icypeas(p):  # its docs: the website rather than the company name. Answer arrives later, see icypeas_result
    return ("POST", "https://app.icypeas.com/api/email-search", {"Authorization": ENV("ICYPEAS_KEY", "")}, None,
            {"firstname": p["first"], "lastname": p["last"], "domainOrCompany": p["domain"] or p["company"]})


SERVICES = {"hunter": hunter, "skrapp": skrapp, "datagma": datagma, "enrich": enrich, "tomba": tomba, "icypeas": icypeas}


def can_ask(name: str, p: dict) -> bool:
    if not p["first"] or not p["last"]:
        return False
    return bool(p["domain"]) if name == "enrich" else bool(p["domain"] or p["company"])


# ---------------------------------------------------------------- reading the replies into one shape
def read(name: str, j: dict) -> dict:
    d = j.get("data") if isinstance(j.get("data"), dict) else j
    if name == "hunter":
        return {"email": d.get("email"), "score": d.get("score"), "status": (d.get("verification") or {}).get("status")}
    if name == "skrapp":
        return {"email": j.get("email"), "score": None, "status": (j.get("quality") or {}).get("status")}
    if name == "datagma":
        return {"email": d.get("email"), "score": None, "status": d.get("status"), "catch_all": d.get("cachAll")}
    if name == "enrich":
        return {"email": d.get("email") if d.get("found") else None, "score": d.get("confidence"), "status": "catch-all" if d.get("isCatchAll") else None}
    if name == "tomba":
        return {"email": d.get("email"), "score": d.get("score"), "status": (d.get("verification") or {}).get("status")}
    items = j.get("items") or [{}]
    found = ((items[0].get("results") or {}).get("emails") or [{}])[0]
    return {"email": found.get("email"), "score": found.get("certainty"), "status": items[0].get("status")}


def send(name: str, p: dict) -> dict:
    method, url, headers, params, body = SERVICES[name](p)
    start = time.time()
    r = httpx.request(method, url, headers=headers, params=params, json=body, timeout=180)
    try:
        j = r.json()
    except ValueError:
        return {"http": r.status_code, "error": "reply was not JSON"}
    if name == "icypeas" and r.status_code == 200 and (j.get("item") or {}).get("_id"):
        j = icypeas_result(j["item"]["_id"], headers)
    out = {"http": r.status_code, "secs": round(time.time() - start, 1), **read(name, j)}
    if r.status_code >= 400:
        out["error"] = str(j.get("detail") or j.get("message") or j.get("errors") or j.get("error"))[:160]
    return out


def icypeas_result(search_id: str, headers: dict) -> dict:
    for _ in range(30):
        time.sleep(4)  # at most 30 reads a minute
        j = httpx.post("https://app.icypeas.com/api/bulk-single-searchs/read", headers=headers, json={"id": search_id}, timeout=60).json()
        status = (j.get("items") or [{}])[0].get("status")
        if status not in (None, "NONE", "SCHEDULED", "IN_PROGRESS"):
            return j
    return {}


def shown(name: str, p: dict) -> str:
    method, url, _, params, body = SERVICES[name](p)
    safe = {k: v for k, v in (params or body or {}).items() if k != "apiId"}
    return f"{name:8} {method:4} {url}\n         {json.dumps(safe)}"


def main() -> None:
    run = "run" in sys.argv[1:]
    people = [person(p) for p in json.loads(ENV("PEOPLE_JSON", "[]"))] or [person(
        {"name": "Dr. Ravi K. Sharma, PMP (Hiring) 🚀", "company": "Example Technologies", "domain": "https://in.example.co.in/about",
         "linkedin": "https://in.linkedin.com/in/ravi-sharma-0000?trk=x"})]  # made-up person, for the dry run
    only = [s for s in ENV("SERVICES", "").split(",") if s] or list(SERVICES)
    if not run:
        print("DRY RUN: nothing is sent. Cleaned input:", json.dumps(people[0]))
        for name in only:
            print(shown(name, people[0]) if can_ask(name, people[0]) else f"{name}: cannot ask (missing name or website)")
        return
    results = []
    for i, p in enumerate(people, 1):
        for name in only:
            r = send(name, p) if can_ask(name, p) else {"skipped": "missing name or website"}
            results.append({"person": i, "service": name, **r})
            print(i, name, r.get("http"), "found" if r.get("email") else "none", r.get("score"), r.get("status"), r.get("error", ""),
                  file=sys.stderr)
    print(json.dumps(results))


main()
