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
    asked = []
    monkeypatch.setattr(referrals, "google", lambda q: asked.append(q) or [{"link": "https://www.linkedin.com/company/acme"},
                                                                        {"link": "https://in.acme.co.in/about"}, {"link": "https://acmefans.org"}])
    search_profiles("Acme Pvt Ltd", "Data Engineer")
    assert asked == ['site:linkedin.com/in "Acme" engineer', 'site:linkedin.com/in "Acme" recruiter']
    assert find_domain("Acme Technologies") == "in.acme.co.in"


def test_two_companies_with_one_name_are_flagged():
    e = lambda *names: [{"employer": n} for n in names]
    assert referrals.shared_name(e("AB INFOTECH LIMITED", "AB Infotech Solutions"))
    assert not referrals.shared_name(e("Aptlogica Technologies", "Aptlogica Technologies (f.k.a. VYAS SYSTEMS)", "Aptlogica", ""))
