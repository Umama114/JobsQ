"""One web search, three services. Each returns the same shape, so the code that reads results doesn't care which was used:
{"title", "link", "snippet", and "rich_snippet" when the service gives the place / role / employer line}.

- serper    google.serper.dev, 1 credit per search of 10 results
- firecrawl api.firecrawl.dev, 2 credits per search of 10 results
- serpapi   serpapi.com, 1 credit per search

SEARCH_PROVIDER in .env picks one; left empty, the first service in ORDER that has a key is used."""
import httpx
from . import config

ORDER = ("serper", "firecrawl", "serpapi")


class SearchError(Exception):
    pass


def _key(provider: str) -> str:
    return {"serper": config.SERPER_KEY, "firecrawl": config.FIRECRAWL_KEY, "serpapi": config.SERPAPI_KEY}.get(provider, "")


def provider() -> str:
    if config.SEARCH_PROVIDER:
        return config.SEARCH_PROVIDER
    return next((p for p in ORDER if _key(p)), "")


# Tested 26 Nov 2026 (test-records/profile_finder_test.md): with a country set, Serper often ignores "site:" (10 of 40 results were profiles;
# without it 18 of 18), and Firecrawl does better without one too. So "site:" searches are sent with no country.
def _serper(query: str, key: str):
    body = {"q": query} if "site:" in query else {"q": query, "gl": "in", "hl": "en"}
    return httpx.post("https://google.serper.dev/search", headers={"X-API-KEY": key}, json=body, timeout=60)


def _firecrawl(query: str, key: str):
    body = {"query": query, "limit": 10, "highlights": False, **({} if "site:" in query else {"country": "IN"})}
    return httpx.post("https://api.firecrawl.dev/v2/search", headers={"Authorization": f"Bearer {key}"}, json=body, timeout=90)


def _serpapi(query: str, key: str):
    return httpx.get("https://serpapi.com/search.json", params={"engine": "google", "q": query, "gl": "in", "hl": "en", "api_key": key}, timeout=60)


def read(name: str, data: dict) -> tuple[list[dict], int]:
    """A service's reply -> (results in the common shape, credits it used)."""
    if name == "serper":
        rows = []
        for r in data.get("organic") or []:
            row = {"title": r.get("title") or "", "link": r.get("link") or "", "snippet": r.get("snippet") or ""}
            if r.get("subtitle"):  # "Bengaluru, Karnataka, India · Recruiter · Acme"
                row["rich_snippet"] = {"top": {"extensions": [x.strip() for x in r["subtitle"].split(" · ")]}}
            rows.append(row)
        return rows, data.get("credits") or 1
    if name == "firecrawl":
        rows = [{"title": r.get("title") or "", "link": r.get("url") or "", "snippet": r.get("description") or ""}
                for r in (data.get("data") or {}).get("web") or []]
        return rows, data.get("creditsUsed") or 0
    return data.get("organic_results") or [], 1


def run(query: str, name: str = "") -> tuple[list[dict], int]:
    name = name or provider()
    if name not in ORDER or not _key(name):
        raise SearchError("Referral search needs SERPER_KEY, FIRECRAWL_KEY or SERPAPI_KEY in .env.")
    call = {"serper": _serper, "firecrawl": _firecrawl, "serpapi": _serpapi}[name]
    for attempt in (1, 2):
        try:
            reply = call(query, _key(name))
            data = reply.json()
        except (httpx.HTTPError, ValueError):
            if attempt == 2:
                raise SearchError("The search service didn't answer. Try again in a few minutes.")
            continue
        if reply.status_code != 200:  # out of credits, bad key, rate limit
            why = data.get("message") or data.get("error") or reply.status_code
            raise SearchError(f"The search service ({name}) refused the request: {str(why)[:150]}")
        return read(name, data)
    return [], 0
