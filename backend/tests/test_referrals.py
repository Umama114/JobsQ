"""Which search results count as proof that someone works at the company. Made-up people; no network."""
from app import referrals

find_email, search_profiles, find_domain = referrals.find_email, referrals.search_profiles, referrals.find_domain  # the real ones; test_agents swaps them out


def row(title, snippet, ext=None):
    r = {"title": title, "link": "https://in.linkedin.com/in/x", "snippet": snippet}
    if ext:
        r["rich_snippet"] = {"top": {"extensions": ext}}
    return r


def test_only_people_who_work_there_now():
    ev = lambda r: referrals.evidence(r, "Acme Technologies Pvt. Ltd.")
    assert ev(row("Ravi Das - Engineer", "Experience · Engineer. Acme Technologies. Jan 2021 - Present 5 years")) == "current"
    assert ev(row("Ravi Das - Engineer at Acme", "Engineer · Experience: Acme Technologies · Location: Pune")) == "listed"
    assert ev(row("Ravi Das - Engineer", "Engineer", ["Pune", "Engineer", "Acme Technologies"])) == "listed"
    # left the company, works somewhere else, or only mentions it
    assert ev(row("Ravi Das - Engineer", "Engineer. Acme Technologies. May 2022 - Apr 2024 2 years")) is None
    assert ev(row("Ravi Das - Engineer", "Engineer", ["Pune", "Engineer", "Other Co"])) is None
    assert ev(row("Ravi Das - Developer | Ex-Acme", "Developer. Experience: Acme")) is None
    assert ev(row("Ravi Das - Developer", "I spent six months at Acme writing a backend.")) is None


def test_job_sites_have_nobody_to_ask():
    assert referrals.is_job_board("RemoteJobsOne") and referrals.is_job_board("iitjobs inc")
    assert not referrals.is_job_board("Firstsource")


def test_picks_colleagues_and_a_recruiter():
    p = lambda name, role, how="listed": {"name": name, "role": role, "evidence": how, "place": "Pune", "linkedin": name}
    found = [p("A B", "Recruiter"), p("C D", "Talent Acquisition"), p("E F", "Software Engineer"), p("G H", "Finance Manager"),
             p("I J", "Developer", "current")]
    picked = [x["name"] for x in referrals.choose(found, {"title": "Software Engineer", "location": "Pune"})]
    assert picked[0] == "I J" and "E F" in picked and "A B" in picked and "G H" not in picked
    bosses = [p("K L", "Vice President - Technology", "current"), p("M N", "Software Engineer"), p("O P", "Developer"), p("Q R", "Recruiter")]
    assert "K L" not in [x["name"] for x in referrals.choose(bosses, {"title": "Software Engineer"})]
    assert [x["name"] for x in referrals.choose(found, {"title": "Software Engineer"}, "find recruiters")][:2] == ["A B", "C D"]


def test_email_from_an_unrelated_company_is_dropped(monkeypatch):
    class Reply:
        status_code = 200

        def __init__(self, email):
            self.email = email

        def raise_for_status(self):
            pass

        def json(self):
            return {"data": {"email": self.email, "score": 95, "verification": {"status": "valid"}}}

    monkeypatch.setattr(referrals.httpx, "get", lambda *a, **k: Reply("ravi@somethingelse.com"))
    assert find_email("Ravi Das", "Acme Technologies", "") == {}
    monkeypatch.setattr(referrals.httpx, "get", lambda *a, **k: Reply("ravi@acme.io"))
    assert find_email("Ravi Das", "Acme Technologies", "")["verified"]


def test_search_and_website_lookup(monkeypatch):
    monkeypatch.setattr(referrals, "known_addresses", lambda d: 0)
    asked = []
    monkeypatch.setattr(referrals, "google", lambda q: asked.append(q) or [{"link": "https://www.linkedin.com/company/acme"},
                                                                        {"link": "https://in.acme.co.in/about"}, {"link": "https://acmefans.org"}])
    search_profiles("Acme Pvt Ltd", "Data Engineer")
    assert asked == ['site:linkedin.com/in "Acme" engineer', 'site:linkedin.com/in "Acme" recruiter']
    assert find_domain("Acme Technologies") == "acme.co.in"


def test_two_companies_with_one_name_are_flagged():
    e = lambda *names: [{"employer": n} for n in names]
    assert referrals.shared_name(e("AB INFOTECH LIMITED", "AB Infotech Solutions"))
    assert not referrals.shared_name(e("Aptlogica Technologies", "Aptlogica Technologies (f.k.a. VYAS SYSTEMS)", "Aptlogica", ""))


def test_one_email_per_job_trying_the_next_person_on_a_miss(monkeypatch):
    found = [{"name": n, "role": "Engineer", "linkedin": n, "evidence": "current", "place": "", "employer": "Acme"} for n in ("A One", "B Two", "C Three")]
    asked = []
    monkeypatch.setattr(referrals.config, "HUNTER_KEY", "k")
    monkeypatch.setattr(referrals.db, "one", lambda *a: {"people": found})  # saved results: no search is made
    monkeypatch.setattr(referrals.db, "run", lambda *a: None)
    monkeypatch.setattr(referrals, "search_profiles", lambda *a: (_ for _ in ()).throw(AssertionError("searched again")))
    monkeypatch.setattr(referrals, "find_domain", lambda company: "acme.com")
    monkeypatch.setattr(referrals, "find_email",
                        lambda name, *a: asked.append(name) or ({"email": "b@acme.com", "score": 90, "verified": True} if name == "B Two" else {}))
    people, _ = referrals.find({"company": "Acme", "title": "Engineer"})
    assert asked == ["A One", "B Two"]  # C is never looked up
    assert [p["email"] for p in people] == ["", "b@acme.com", ""]
    referrals.find({"company": "Acme", "title": "Engineer"})
    assert asked == ["A One", "B Two"]  # the same company again costs nothing


def test_people_abroad_are_left_out_and_city_spellings_match():
    p = lambda name, place: {"name": name, "role": "Engineer", "evidence": "listed", "place": place, "linkedin": name}
    found = [p("A B", "Portland, Oregon, United States"), p("C D", ""), p("E F", "Indianapolis, Indiana"), p("G H", "Pune, India"),
             p("I J", "Bengaluru, Karnataka, India")]
    assert [x["name"] for x in referrals.choose(found, {"title": "Engineer", "location": "Bangalore"})] == ["I J", "G H", "C D"]


def test_city_is_searched_then_the_country(monkeypatch):
    asked = []
    monkeypatch.setattr(referrals, "google", lambda q: asked.append(q) or [])
    search_profiles("Acme", "Data Engineer", "Pune, Maharashtra")
    assert asked == ['site:linkedin.com/in "Acme" engineer Pune', 'site:linkedin.com/in "Acme" recruiter Pune',
                     'site:linkedin.com/in "Acme" engineer India', 'site:linkedin.com/in "Acme" recruiter India']


def test_the_exact_name_on_com_wins_over_a_local_site(monkeypatch):
    monkeypatch.setattr(referrals, "google",
                        lambda q: [{"link": "https://www.amazon.in/"}, {"link": "https://www.amazon.jobs/x"}, {"link": "https://www.amazon.com/"}])
    monkeypatch.setattr(referrals, "known_addresses", lambda d: 0)
    assert find_domain("Amazon") == "amazon.com"
    monkeypatch.setattr(referrals, "google", lambda q: [{"link": "https://www.persistentsystems.com/"}, {"link": "https://www.persistent.com/"}])
    monkeypatch.setattr(referrals, "known_addresses", lambda d: {"persistent.com": 12000, "persistentsystems.com": 300}[d])
    assert find_domain("Persistent Systems") == "persistent.com"


def test_enrich_can_find_the_email_instead(monkeypatch):
    sent = []

    class Reply:
        status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            return {"data": {"found": True, "email": "preety@acme.com", "confidence": "high", "isCatchAll": True}}

    monkeypatch.setattr(referrals.config, "EMAIL_PROVIDER", "enrich")
    monkeypatch.setattr(referrals.httpx, "post", lambda url, **k: sent.append(k["json"]) or Reply())
    assert find_email("Dr.Preety Kumari, PMP", "Acme", "acme.com") == {"email": "preety@acme.com", "score": "high", "verified": False}
    assert sent == [{"firstName": "Preety", "lastName": "Kumari", "domain": "acme.com"}]
    assert find_email("Srinivas B.S", "Acme", "acme.com") == {} and len(sent) == 1  # no usable surname: not asked
