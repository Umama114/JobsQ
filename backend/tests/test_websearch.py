"""All three search services are read into one shape. Made-up replies in each service's real format; no network."""
from app import referrals, websearch

SNIPPET = "Experience: Acme Technologies · Education: X University · Location: Pune Division · 300 connections"


def test_each_service_is_read_the_same_way():
    serper = {"organic": [{"title": "Ravi Das - Engineer", "link": "https://in.linkedin.com/in/r", "snippet": SNIPPET,
                           "subtitle": "Pune, India · Engineer · Acme Technologies"}], "credits": 1}
    firecrawl = {"data": {"web": [{"title": "Ravi Das - Engineer", "url": "https://in.linkedin.com/in/r", "description": SNIPPET}]}, "creditsUsed": 2}
    for name, reply, credits, place in (("serper", serper, 1, "Pune, India"), ("firecrawl", firecrawl, 2, "Pune Division")):
        rows, used = websearch.read(name, reply)
        person = referrals.person_from(rows[0], "Acme")
        assert used == credits and person["name"] == "Ravi Das" and person["place"] == place and person["evidence"] == "listed"


def test_profile_searches_are_sent_without_a_country(monkeypatch):
    sent = []
    monkeypatch.setattr(websearch.httpx, "post", lambda url, **k: sent.append(k["json"]))
    websearch._serper('site:linkedin.com/in "Acme" engineer', "k")
    websearch._serper('"Acme" official website', "k")
    websearch._firecrawl('site:linkedin.com/in "Acme" engineer', "k")
    assert "gl" not in sent[0] and sent[1]["gl"] == "in" and "country" not in sent[2]
