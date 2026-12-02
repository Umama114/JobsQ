from app import draft_rules as r

PROFILE = {
    "name": "SAMPLE PERSON", "years_experience": 8, "headline": "Data Engineer",
    "skills": [{"group": "Data", "items": ["Databricks", "PySpark", "Azure Data Factory (ADF)", "SQL"]}],
    "education": [{"school": "Osmania University, Hyderabad"}],
    "experience": [{"title": "Senior Data Engineer", "org": "Acme Corp – Pune", "bullets": [
        "Built Databricks pipelines in PySpark for claims data, improving processing efficiency by 45% through partition tuning.",
        "Maintained dashboards."]}],
}
JOB = {"title": "Senior Data Engineer – Databricks, PySpark (Remote)", "company": "Beta Ltd", "location": "Pune", "description": "Need Databricks, PySpark and SQL. Job ID: BX-4471.",
       "link": "https://jobs.example.com/view/1?utm_source=x&id=9"}
PEOPLE = {"peer": {"name": "Dr. Ravi K. Sharma", "role": "Data Engineer"}, "recruiter": {"name": "Meera Rao", "role": "Talent Acquisition Partner"},
          "alum": {"name": "Asha Nair", "role": "Data Engineer", "education": "Osmania University"},
          "known": {"name": "Tom Lee", "role": "Engineer", "known": True}, "payroll": {"name": "Sam Roy", "role": "US Payroll Specialist"}}


def test_short_result_keeps_the_number_and_the_facts():
    assert r.short_result(PROFILE, ["Databricks"]) == "improved processing efficiency by 45% at Acme Corp"


def test_first_line_follows_the_order():
    skills = r.matched_skills(PROFILE, JOB)
    assert [r.hook_kind(PROFILE, p, skills) for p in PEOPLE.values()] == ["proof", "fit", "school", "known", "fit"]


def test_shared_school_needs_the_distinctive_name():
    assert r.shared_school(PROFILE, {"education": "Osmania University"}) == "Osmania University"
    assert r.shared_school(PROFILE, {"education": "Anna University"}) == ""
    assert r.shared_school(PROFILE, {"education": ""}) == ""


def test_note_is_within_200_and_never_asks_for_the_referral():
    for p in PEOPLE.values():
        m = r.linkedin(PROFILE, JOB, p)
        assert len(m["note"]) <= r.NOTE_LIMIT
        assert not r.check("note", m, False) if m["note"] else True
        assert len(m["followup"].split()) <= r.FOLLOWUP_WORDS
    assert r.linkedin(PROFILE, JOB, PEOPLE["known"])["note"] == ""


def test_applied_is_said_only_when_pressed():
    assert "applied" not in r.linkedin(PROFILE, JOB, PEOPLE["peer"], False)["followup"]
    assert "applied" not in r.email(PROFILE, JOB, PEOPLE["peer"], False)["body"]
    assert "I've applied" in r.linkedin(PROFILE, JOB, PEOPLE["peer"], True)["followup"]


def test_email_has_the_link_without_tracking_the_id_the_paste_lines_and_a_way_out():
    e = r.email(PROFILE, JOB, PEOPLE["recruiter"])
    assert "https://jobs.example.com/view/1?id=9" in e["body"] and "utm_" not in e["body"]
    assert "BX-4471" in e["body"] and "BX-4471" in e["subject"]
    assert "paste into the referral form" in e["body"] and "No problem at all" in e["body"]
    assert len(e["body"].split()) <= r.EMAIL_WORDS
    assert r.check("email", e, False, PROFILE, JOB) == []


def test_subject_has_the_first_name_within_nine_words():
    assert r.email(PROFILE, JOB, PEOPLE["peer"])["subject"] == "Ravi, referral request: Senior Data Engineer role (ID BX-4471)"
    assert r.subject_line("", "Senior Data Engineer", "") == "Referral request: Senior Data Engineer role"
    assert len(r.subject_line("Ravi", "Principal Staff Machine Learning Platform Engineer", "BX-4471").split()) <= 9


def test_follow_up_says_what_was_seen_of_a_colleague_and_uses_the_short_result():
    f = r.linkedin(PROFILE, JOB, PEOPLE["peer"])["followup"]
    assert "I saw you're a Data Engineer at Beta Ltd." in f and "I improved processing efficiency by 45% at Acme Corp." in f
    assert "seen" not in r.linkedin(PROFILE, JOB, PEOPLE["recruiter"])["followup"] and "I saw you're" not in r.linkedin(PROFILE, JOB, PEOPLE["recruiter"])["followup"]


def test_check_catches_what_it_should():
    bad = {"note": "Hi, hope you're well! Can you refer me? " + "x" * 200}
    problems = " ".join(r.check("note", bad, False))
    assert "characters" in problems and "asks for a referral" in problems and "hope you're well" in problems
    assert any("applied" in p for p in r.check("followup", {"followup": "I've applied for it."}, False))


def test_names_are_cleaned():
    assert r.first_name("Dr. Ravi K. Sharma, PMP (Hiring)") == "Ravi"
    assert r.first_name("") == ""
