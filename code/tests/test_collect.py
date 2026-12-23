import json
from datetime import date

import collect


def test_mit_titles_and_subjects():
    site = "".join(f"<loc>https://ocw.mit.edu/courses/{s}/sitemap.xml</loc>" for s in ("6-006-introduction-to-algorithms-spring-2020", "21h-134j-medieval-economic-history-in-comparative-perspective-fall-2006", "2-003j-dynamics-and-vibration-13-013j-fall-2002", "res-18-001-calculus-fall-2023"))
    a, b, c, d = collect.mit(lambda url: site)
    assert (a["t"], a["y"], a["o"], a["r"]) == ("Introduction to Algorithms", 2020, ["Computer science", "Engineering"], "CC BY-NC-SA")
    assert b["t"] == "Medieval Economic History in Comparative Perspective" and b["o"] == ["History and ideas"] and c["t"] == "Dynamics and Vibration" and d["t"].startswith("Calculus")


def test_futurelearn_prices():
    c = lambda name, model, is_open=True: {"name": name, "url": f"https://www.futurelearn.com/courses/{name}?utm=x", "open_for_enrolment": is_open, "runs": [{"business_model": model, "duration_in_weeks": 3}], "hours_per_week": "4", "has_certificates": True, "organisation": {"name": "Uni"}, "language": "en", "categories": ["History"]}
    found = collect.futurelearn(lambda url: json.dumps([c("one", "sponsored_access"), c("two", "upgraded_access"), c("three", "paid_for_access"), c("four", "sponsored_access", False)]))
    assert [(x["c"], x["h"]) for x in found] == [("free", 12), ("part", 12), ("paid", 12)] and "utm" not in found[0]["u"]


def test_reader_list_in_two_languages():
    pages = {"en": "### Index\n* [Algorithms](#a)\n\n### Robotics\n* [Robots \\| Part 1](https://www.youtube.com/playlist?list=1) - Ann (freeCodeCamp)\n* [Bad](javascript:alert(1))\n", "ar": "### Python\n* [تعلم بايثون](https://www.udemy.com/course/x) - Elzero\n"}
    found = [x for x in collect.reader_lists(lambda url: next((t for k, t in pages.items() if url.endswith(k + ".md")), "")) if x]
    assert [(x["t"], x["p"], x["l"], x["k"]) for x in found] == [("Robots: Part 1", "YouTube", "en", "video"), ("تعلم بايثون", "Udemy", "ar", "course")]


def test_moochub_keeps_the_licence():
    row = {"attributes": {"name": "KI verstehen", "url": "https://example.org/ki", "inLanguage": ["de"], "duration": "P4W", "workload": {"timeValue": 2, "timeUnit": "h/week"}, "access": ["free"], "license": [{"identifier": "CC-BY-SA-4.0"}], "contributor": [{"name": "TU Graz", "type": "Organization"}]}}
    x, = collect.moochub("https://example.org", "iMooX")(lambda url: json.dumps({"data": [row]}))
    assert (x["h"], x["r"], x["s"], x["l"], x["c"]) == (8, "CC BY-SA", "TU Graz", "de", "free")


def test_doubles_go_away_and_broken_platforms_keep_their_courses():
    make = lambda t, u, **k: collect.make(t, u, "MIT OpenCourseWare", **k)
    def broken(): raise OSError("down")
    old = {"courses": [{**make("Old", "https://example.org/old"), "f": "B"}], "sources": {"B": {"count": 1, "day": "2026-01-01"}}}
    found = collect.collect({"A": lambda: [make("Physics", "https://example.org/1", year=2005), make("Physics", "https://example.org/2", year=2020), make("Maths", "https://www.example.org/3/"), make("Maths again", "http://example.org/3")], "B": broken}, old, date(2026, 12, 23), say=lambda _: None)
    mine = [c["u"] for c in found["courses"] if c["f"] in "AB"]
    assert mine == ["https://example.org/2", "https://www.example.org/3/", "https://example.org/old"] and found["sources"]["B"]["day"] == "2026-01-01"


def test_saved_library_is_complete():
    data = collect.load()
    names = {*collect.SHELVES, "More"}
    assert len(data["courses"]) > 7000 and len(data["platforms"]) >= 25
    for c in data["courses"]:
        assert c["u"].startswith("http") and c["t"] and c["c"] in ("free", "part", "paid") and set(c["o"]) <= names, c
    assert not any(c["f"] in ("Coursera", "edX") for c in data["courses"])          # their rules do not allow it
    for shelf in collect.SHELVES:
        assert sum(shelf in c["o"] for c in data["courses"]) > 100, shelf
