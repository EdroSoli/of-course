"""Collects courses from platforms that share their catalogue openly, and joins them in one library.

Only facts are kept: title, platform, school, language, length, price kind, certificate and the link.
Coursera, edX and Udemy do not allow apps to copy their catalogue, so the page only opens a search there.
Start it with: python collect.py
"""
import gzip
import html
import json
import re
import sys
import time
import unicodedata
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).parent
AGENT = {"User-Agent": "OfCourse/1.0 (student project that links to courses)", "Accept-Language": "en"}
BOOKS = "https://raw.githubusercontent.com/EbookFoundation/free-programming-books/main/courses/free-courses-{}.md"

# The shelves of the library. A course can stand on two of them.
SHELVES = {
    "Computer science": r"programm|software|python|java\b|javascript|\bc\+\+|\bc#|\.net|\bweb\b|html|\bcss\b|coding|developer|devops|git\b|github|linux|database|\bsql\b|algorithm|operating system|computer|cyber|security|cloud|azure|network|\bapp\b|apps\b|blockchain|kubernetes|docker|power platform|power apps|dynamics 365|microsoft 365|windows|informati[kc]|programmazione|ict\b",
    "Data and AI": r"\bdata\b|machine learning|deep learning|artificial intelligence|\bai\b|neural|statistic|analytics|big data|power bi|generative|llm|chatgpt|copilot|computer vision|natural language|\bdonn[ée]es\b|intelligence artificielle|künstliche intelligenz|\bki\b",
    "Engineering": r"engineer|robot|electronic|electric|mechanic|circuit|control system|thermodynam|aerospace|aircraft|manufactur|materials|structural|civil|automotive|energy|nuclear|ingegneri|ingénieur|technik|embedded|arduino|\biot\b|construction|architecture of|plc\b|matlab|hydraul|transport",
    "Mathematics": r"fractals?|proofs?\b|mathem|algebra|calculus|geometry|probability|differential equation|topology|number theory|statistics|combinatori|logic\b|analysis i|graph theory|mathémat|matemat",
    "Natural sciences": r"\bwater\b|acqua|natur|physic|chemi|biolog|astronom|geolog|earth|climate|environment|ecolog|quantum|ocean|genetic|genom|evolution|planet|botan|biodivers|scienze|umwelt|climat",
    "Health": r"salute|physiolog|health|medic|nurs|clinical|patient|disease|cancer|pharma|anatomy|nutrition|psychiatr|\bmental|dementia|surg|dental|\bcare\b|healthcare|covid|santé|gesundheit|autis|midwi|vaccin|epidemi",
    "Business and money": r"economia|impresa|organization|business|management|marketing|finance|financial|account|econom|entrepreneur|leadership|project management|strategy|investment|supply chain|human resources|startup|commerce|gestion|entreprise|wirtschaft|negotiat|agile|sales",
    "Arts and design": r"\bart\b|\barts\b|design|music|film|photograph|architecture|theatre|theater|fashion|drawing|painting|creative|animation|game design|media|dance|museum|cinema|musi[ck]|poetry",
    "History and ideas": r"\bstoria|letteratur|filosof|literary|heritage|patrimonio|histor|philosoph|religio|ethic|literature|classic|ancient|medieval|roman|greek|archaeolog|anthropolog|cultur|civilization|theology|bible|novel|shakespeare|humanit|geschichte|histoire|war\b|renaissance",
    "Languages and writing": r"\benglish\b|french|spanish|german|italian|chinese|japanese|korean|arabic|russian|portuguese|language|linguist|writing|ielts|toefl|grammar|rhetoric|\bfrançais\b|deutsch|netherlands|dutch|norwegian|speaking",
    "Society and law": r"diritto|societ|personalit|communicat|soft skills|politic|\blaw\b|legal|justice|society|social|sociolog|government|policy|international relation|human rights|gender|women|psycholog|migration|urban|city|cities|peace|democra|droit|recht|gesellschaft|sustainab|développement durable|journalis",
    "Teaching and learning": r"didattic|insegna|scuola|\boer\b|teach|education|classroom|school|pedagog|learning design|child|student|teacher|enseign|lehr|lernen|didakt|study skills|curriculum|e-learning|mooc",
}
OCW = {"1": ["Engineering"], "2": ["Engineering"], "3": ["Engineering"], "4": ["Arts and design"], "5": ["Natural sciences"], "6": ["Computer science", "Engineering"], "7": ["Natural sciences"], "8": ["Natural sciences"], "9": ["Health", "Natural sciences"], "10": ["Engineering"], "11": ["Society and law"], "12": ["Natural sciences"], "14": ["Business and money"], "15": ["Business and money"], "16": ["Engineering"],
       "17": ["Society and law"], "18": ["Mathematics"], "20": ["Engineering", "Health"], "21A": ["History and ideas", "Society and law"], "21F": ["Languages and writing"], "21G": ["Languages and writing"], "21H": ["History and ideas"], "21L": ["History and ideas"], "21M": ["Arts and design"], "21W": ["Languages and writing"], "22": ["Engineering"], "24": ["History and ideas"], "CMS": ["Arts and design"], "HST": ["Health"], "IDS": ["Data and AI"], "MAS": ["Arts and design", "Computer science"], "STS": ["History and ideas", "Society and law"], "WGS": ["Society and law"], "SP": ["Society and law"], "ES": ["Engineering"], "EC": ["Engineering"]}
YALE = {"african-american-studies": "History and ideas", "american-studies": "History and ideas", "astronomy": "Natural sciences", "biomedical-engineering": "Engineering", "chemistry": "Natural sciences", "classics": "History and ideas", "ecology-and-evolutionary-biology": "Natural sciences", "economics": "Business and money", "english": "History and ideas", "environmental-studies": "Natural sciences", "geology-and-geophysics": "Natural sciences", "history": "History and ideas",
        "history-of-art": "Arts and design", "italian-language-and-literature": "History and ideas", "molecular-cellular-and-developmental-biology": "Natural sciences", "music": "Arts and design", "philosophy": "History and ideas", "physics": "Natural sciences", "political-science": "Society and law", "psychology": "Society and law", "religious-studies": "History and ideas", "sociology": "Society and law", "spanish-and-portuguese": "History and ideas"}
KNOWN = {"youtube.com": "YouTube", "youtu.be": "YouTube", "udemy.com": "Udemy", "coursera.org": "Coursera", "edx.org": "edX", "udacity.com": "Udacity", "khanacademy.org": "Khan Academy", "freecodecamp.org": "freeCodeCamp", "ocw.mit.edu": "MIT OpenCourseWare", "nptel.ac.in": "NPTEL", "kaggle.com": "Kaggle", "codecademy.com": "Codecademy", "github.com": "GitHub", "microsoft.com": "Microsoft Learn", "futurelearn.com": "FutureLearn", "openclassrooms.com": "OpenClassrooms", "edraak.org": "Edraak", "maharatech.gov.eg": "Mahara-Tech"}


def read(url, wait=40):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=wait) as answer:
                page = answer.read(20_000_000)
                return (gzip.decompress(page) if page[:2] == b"\x1f\x8b" else page).decode("utf-8", "replace")
        except OSError as problem:
            if attempt == 2:
                raise
            time.sleep((20 if getattr(problem, "code", 0) == 429 else 3) * (attempt + 1))


def text(code):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", html.unescape(re.sub(r"<[^>]+>", " ", code or "")))).strip()


def shelves(title, extra="", first=()):
    found = {name: (3 * len(re.findall(words, title, re.I)) + len(re.findall(words, extra, re.I))) for name, words in SHELVES.items()}
    best = sorted((n for n, v in found.items() if v), key=lambda n: -found[n])
    return list(dict.fromkeys([*first, *best]))[:2] or ["More"]


def make(title, url, platform, school="", lang="en", price="free", cert=False, hours=0, level="", kind="course", on=None, extra="", reuse="", year=0):
    """price: free, part (free to start, some things cost money) or paid."""
    title = re.sub(r"\s*\\?\|\s*", ": ", text(title)).replace("\\", "").strip(" -–:")
    if len(title) < 3 or not re.match(r"https?://[^\s<>\"']+$", url):
        return None
    return {"t": title[:180], "u": url, "p": platform, "s": text(school)[:90], "l": lang[:2].lower(), "c": price, "z": bool(cert), "h": round(hours) if hours >= 1 else (1 if hours else 0), "v": level, "k": kind, "o": on or shelves(title, extra), "r": reuse, "y": year}


# --- One function for every platform -------------------------------------------------------------------------------------

def mit(fetch=read):
    """MIT OpenCourseWare. The map of the site has the number, the title and the year of every course."""
    found = []
    for slug in re.findall(r"<loc>https://ocw\.mit\.edu/courses/([\w-]+)/sitemap\.xml</loc>", fetch("https://ocw.mit.edu/sitemap.xml")):
        m = re.match(r"(res-)?([a-z]*\d*[a-z]?)-(.+?)(?:-(fall|spring|summer|january-iap)-(\d{4}))?$", slug)
        if not m:
            continue
        words = re.sub(r"^(?:\w{0,4}\d+\w{0,2}(?:-\d+)?-)+", "", m[3])
        title = " ".join(w if w in ("and", "of", "the", "in", "to", "for", "a", "an", "with", "on", "from", "by") and i else ROMAN.get(w, w.capitalize()) for i, w in enumerate(words.split("-")))
        title = re.sub(r"(?: \d+\w?)+ \d{2,3}\w?$", "", title)     # "Dynamics and Vibration 13 013j" has a second number
        department = m[2].upper()
        found.append(make(title, f"https://ocw.mit.edu/courses/{slug}/", "MIT OpenCourseWare", "MIT", on=OCW.get(department) or shelves(title), reuse="CC BY-NC-SA", year=int(m[5] or 0), level="university"))
    return found


ROMAN = {"i": "I", "ii": "II", "iii": "III", "iv": "IV", "mit": "MIT", "us": "US", "ai": "AI", "dna": "DNA", "3d": "3D", "c": "C", "matlab": "MATLAB", "r": "R", "it": "IT", "gis": "GIS", "stem": "STEM", "gps": "GPS", "cad": "CAD", "mri": "MRI", "hst": "HST", "un": "UN"}


def yale(fetch=read):
    """Open Yale Courses: complete lectures, many of them about history and literature."""
    page, found = fetch("https://oyc.yale.edu/courses"), {}
    for path, label in re.findall(r'<a[^>]+href="(/[a-z-]+/[a-z]+-\d+[\w-]*)"[^>]*>(.*?)</a>', page, re.S):
        label = text(label)
        if len(label) > 5 and not re.match(r"^[A-Z]{3,4} \d", label):
            found[path] = make(label, "https://oyc.yale.edu" + path, "Open Yale Courses", "Yale University", on=[YALE.get(path.split("/")[1], "More")], reuse="CC BY-NC-SA", level="university")
    return list(found.values())


def futurelearn(fetch=read):
    found = []
    for c in json.loads(fetch("https://www.futurelearn.com/feeds/courses")):
        run = (c.get("runs") or [{}])[-1]
        if not c.get("open_for_enrolment"):
            continue
        price = {"sponsored_access": "free", "upgraded_access": "part"}.get(run.get("business_model"), "paid")
        hours = float(c.get("hours_per_week") or 0) * float(run.get("duration_in_weeks") or 0)
        found.append(make(c["name"], c["url"].split("?")[0], "FutureLearn", (c.get("organisation") or {}).get("name", ""), c.get("language", "en"), price, c.get("has_certificates"), hours, {"Introductory": "beginner", "Intermediate": "intermediate", "Advanced": "advanced"}.get(c.get("course_level"), ""), extra=" ".join(c.get("categories") or []) + " " + " ".join(c.get("topics") or [])))
    return found


def fun(fetch=read):
    """France Université Numérique. Most courses are in French."""
    found, start = [], 0
    while start < 3000:
        page = json.loads(fetch(f"https://www.fun-mooc.fr/api/v1.0/courses/?limit=100&offset={start}"))
        for c in page["objects"]:
            run = (c.get("course_runs") or [{}])[0]
            weeks, hours = re.search(r"\d+", c.get("duration") or ""), re.search(r"\d+", c.get("effort") or "")
            found.append(make(c["title"], "https://www.fun-mooc.fr" + c["absolute_url"], "FUN", c.get("organization_highlighted") or "", (run.get("languages") or ["fr"])[0], {"free": "free", "partially_free": "part", "paid": "paid", "subscription": "paid"}.get(c.get("offer"), "free"), bool(c.get("certificate_offer")), int(hours[0]) if hours else 0))
        start += 100
        if start >= page["meta"]["total_count"]:
            return found
    return found


def moochub(url, name):
    """MOOChub is an open format that some European platforms use to share their courses."""
    def get(fetch=read):
        found = []
        for row in json.loads(fetch(url))["data"]:
            a = row["attributes"]
            weeks, load = re.search(r"P(\d+)W", str(a.get("duration") or "")), (a.get("workload") or {})
            hours = (int(weeks[1]) if weeks else 0) * float(load.get("timeValue") or 0) if "week" in str(load.get("timeUnit", "")) else 0
            licence = next((x.get("identifier") or "" for x in a.get("license") or [] if x), "").replace("-4.0", "").replace("-", " ", 1)
            free = "free" in str(a.get("access")).lower() or any((o or {}).get("price") == 0 for o in a.get("offer") or a.get("offers") or [])
            school = next((c.get("name", "") for c in a.get("contributor") or [] if c.get("type") == "Organization"), name)
            found.append(make(a["name"], a["url"], name, school, (a.get("inLanguage") or ["en"])[0], "free" if free else "part", True, hours, extra=text(a.get("description"))[:600], reuse=licence if licence.startswith("CC") else ""))
        return found
    return get


def microsoft(fetch=read):
    return [make(p["title"], p["url"].split("?")[0], "Microsoft Learn", "Microsoft", "en", "free", False, p.get("duration_in_minutes", 0) / 60, (p.get("levels") or [""])[0], "path", extra=p.get("summary", "") + " " + " ".join(p.get("products", [])))
            for p in json.loads(fetch("https://learn.microsoft.com/api/catalog/?type=learningPaths&locale=en-us"))["learningPaths"]]


def reader_lists(fetch=read):
    """The list of free courses of the Free Ebook Foundation (CC BY 4.0). People from everywhere add to it."""
    found = []
    for lang in ("en", "ar", "it", "fr", "es", "de"):
        heading = ""
        for line in fetch(BOOKS.format(lang)).splitlines():
            if m := re.match(r"#{3,4} (.*)", line):
                heading = text(re.sub(r"\\", "", m[1]))
            elif (m := re.match(r"\s*[*-] \[([^\]]+)\]\((https?://[^)\s]+(?:\([^)\s]*\)[^)\s]*)*)\)(.*)", line)) and heading.lower()[:5] not in ("index", "indic", "0 - m", "inhal"):
                host = re.sub(r"^www\.", "", urlparse(m[2]).netloc.lower())
                platform = next((n for h, n in KNOWN.items() if host == h or host.endswith("." + h)), host)
                author = re.sub(r"\*?\([^)]*\)\*?|[*:]", "", m[3]).strip(" -–")
                found.append(make(m[1], m[2], platform, author, lang, "free", False, 0, kind="video" if platform == "YouTube" else "course", on=shelves(m[1] + " " + heading, "programming software"), extra=heading))
    return found


NPTEL = {"Aerospace": "Engineering", "Agricultur": "Engineering", "Architect": "Arts and design", "Biotech": "Natural sciences", "Biological": "Natural sciences", "Chemical": "Engineering", "Chemistry": "Natural sciences", "Physic": "Natural sciences", "Atmospher": "Natural sciences", "Environment": "Natural sciences", "Humanities": "History and ideas", "Law": "Society and law", "Management": "Business and money", "Mathematics": "Mathematics", "Computer": "Computer science", "Design": "Arts and design", "Engineering": "Engineering", "Metallurgy": "Engineering", "Textile": "Engineering", "Ocean": "Engineering"}


def nptel(fetch=read):
    """NPTEL: the universities of technology of India. Complete lectures as videos, free. The exam costs a little."""
    page = html.unescape(fetch("https://nptel.ac.in/courses"))
    fields = dict(re.findall(r'"id":\[0,(\d{3})\],"name":\[0,"([^"]+)"\]', page))
    found = []
    for number, title, person, field, weeks, more in {m[0]: m for m in re.findall(r'\["(\d{9})","((?:[^"\\]|\\.)+)","([^"]*)",\d+,(\d+),\d+,(\d+),"[^"]*",[^\[\]]*?"(noc\w*|)"', page)}.values():
        name = fields.get(field, "")
        shelf = next((v for k, v in NPTEL.items() if k in name), "")
        found.append(make(title.replace('\\"', '"'), "https://nptel.ac.in/courses/" + number, "NPTEL", person or "IIT, India", "en", "free", bool(more), 0, "university", "video", on=shelves(title, first=[shelf]) if shelf else None, extra=name))
    return found


def textbooks(fetch=read):
    """Open Textbook Library, University of Minnesota (CC BY 4.0). They ask programs to be slow, so I read only their map: one page."""
    small = {"and", "of", "the", "in", "to", "for", "a", "an", "with", "on", "from", "by", "or", "at", "as"}
    found = []
    for path in re.findall(r"<loc>https://open\.umn\.edu/opentextbooks/textbooks/([\w-]+)</loc>", fetch("https://open.umn.edu/sitemap.xml.gz")):
        words = re.sub(r"^\d+$|-(?:\d{4,}|[0-9a-f]{8}.*)$", "", path).split("-")
        title = " ".join(w if w in small and i else ROMAN.get(w, w.capitalize()) for i, w in enumerate(words))
        title = re.sub(r"\b(\w{3,}) S\b", r"\1's", title)
        if path not in ("submit", "newest", "in_development") and len(title) > 4:
            found.append(make(title, "https://open.umn.edu/opentextbooks/textbooks/" + path, "Open Textbook Library", "", "es" if re.search(r"\b(?:de|para|introducci|espa)", path) else "en", "free", level="university", kind="book", reuse="see the book"))
    return found


def federica(fetch=read):
    """Federica Web Learning, the University of Naples. Free, and mostly in Italian."""
    found = {}
    for card in re.split(r'<div class="mooc-main-box', re.sub(r"\s+", " ", fetch("https://www.federica.eu/tutti-i-mooc/")))[1:]:
        link, words = re.search(r'<a href="(https://lms\.federica\.eu/course/view\.php\?id=\d+)"[^>]*>(.*?)</a>', card, re.S), [text(x) for x in re.findall(r'small-info-regular">(.*?)</div>', card, re.S)]
        if link:
            person = re.search(r'docente-box">(.*?)</div>', card, re.S)
            found[link[1]] = make(link[2], link[1], "Federica", text(person[1]) if person else "University of Naples Federico II", next((w.lower() for w in words if len(w) == 2), "it"), "free", level="university")
    return list(found.values())


def mahara(fetch=read):
    """Mahara-Tech, free technology courses in Arabic from the Egyptian Ministry of Communications."""
    found = {}
    for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 110, 229, 278, 285, 300, 301, 302):
        for url, title in re.findall(r'<a href="(https://maharatech\.gov\.eg/course/view\.php\?id=\d+)"><h5>(.*?)</h5>', fetch(f"https://maharatech.gov.eg/course/index.php?categoryid={n}"), re.S):
            found[url] = make(title, url, "Mahara-Tech", "ITI, Egypt", "ar", "free", True, extra="programming software")
        time.sleep(0.4)
    return list(found.values())


def polimi(fetch=read):
    """POK, the free courses of Politecnico di Milano."""
    found = {}
    for n in range(0, 15):
        cards = re.split(r'<div class="rui-course-card "', re.sub(r"\s+", " ", fetch(f"https://www.pok.polimi.it/course/index.php?categoryid=1&perpage=20&page={n}")))[1:]
        new = {}
        for card in cards:
            url, title, lang = re.search(r'href="(https://www\.pok\.polimi\.it/course/view\.php\?id=\d+)"', card), re.search(r'<h\d[^>]*>(.*?)</h\d>|aria-label="([^"]{6,})"[^>]*>\s*</a>', card, re.S), re.search(r'rui-icon-container">\s*([a-z]{2})\s*</div>', card)
            if url and title:
                new[url[1]] = make(re.sub(r"^(?:Course name|Nome del corso|Titolo del corso)\s+", "", text(title[1] or title[2])), url[1], "POK, Politecnico di Milano", "Politecnico di Milano", lang[1] if lang else "en", "free", True, level="university")
        if not set(new) - set(found):
            break
        found.update(new)
        time.sleep(0.5)
    return list(found.values())


def by_hand():
    more = json.loads((HERE / "data" / "more.json").read_text(encoding="utf-8"))
    return [make(**c) for c in more["courses"]], more["platforms"]


SOURCES = {"MIT OpenCourseWare": mit, "Open Yale Courses": yale, "FutureLearn": futurelearn, "FUN": fun, "openHPI": moochub("https://open.hpi.de/bridges/moochub/courses", "openHPI"), "iMooX": moochub("https://imoox.at/mooc/local/moochubs/classes/webservice.php", "iMooX"), "Microsoft Learn": microsoft, "Free Ebook Foundation list": reader_lists, "NPTEL": nptel, "Open Textbook Library": textbooks, "Federica, Naples": federica, "Mahara-Tech": mahara, "POK, Politecnico di Milano": polimi}


def collect(sources=SOURCES, old=None, today=None, say=print):
    """When a platform does not answer, its old courses stay."""
    today, old, state, result = today or date.today(), old or {"courses": [], "sources": {}}, {}, []

    def one(name):
        try:
            return name, [c for c in sources[name]() if c], None
        except Exception as problem:
            return name, [], problem
    with ThreadPoolExecutor(8) as team:
        for name, found, problem in team.map(one, sources):
            if found:
                state[name] = {"count": len(found), "day": today.isoformat()}
            else:
                say(f"{name}: no answer ({problem or 'nothing came'}), so I keep the old ones")
                found = [c for c in old["courses"] if c.get("f") == name]
                state[name] = {**old["sources"].get(name, {"day": ""}), "count": len(found)}
            result += [{**c, "f": name} for c in found]
    hand, platforms = by_hand()
    result = [{**c, "f": "Chosen by hand"} for c in hand if c] + result
    seen, clean = set(), []
    for c in result:
        key = re.sub(r"^https?://(www\.)?|/$", "", c["u"].lower())
        if key not in seen:
            seen.add(key)
            clean.append(c)
    newest = {}                                             # MIT keeps the old years of the same course. The newest one is enough
    for c in clean:
        if c["p"] == "MIT OpenCourseWare" and c.get("y"):
            newest[c["t"].lower()] = max(c["y"], newest.get(c["t"].lower(), 0))
    clean = [c for c in clean if c["p"] != "MIT OpenCourseWare" or not c.get("y") or c["y"] == newest[c["t"].lower()]]
    return {"made": today.isoformat(), "courses": clean, "sources": state, "platforms": platforms}


def save(data, file=HERE / "data.js"):
    """One line for every course, without the empty fields, so that the file stays small."""
    small = {**data, "courses": [{k: v for k, v in c.items() if v not in ("", 0, False)} for c in data["courses"]]}
    fresh = Path(f"{file}.new")
    fresh.write_text("window.DATA = " + json.dumps(small, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/").replace('},{"t"', '},\n{"t"') + ";\n", encoding="utf-8", newline="\n")
    fresh.replace(file)


def load(file=HERE / "data.js"):
    return json.loads(file.read_text(encoding="utf-8").removeprefix("window.DATA = ").rstrip().removesuffix(";")) if file.exists() else None


if __name__ == "__main__":
    only = sys.argv[1:]
    fresh = collect({k: v if not only or k in only else (lambda: []) for k, v in SOURCES.items()}, old=load(), say=(lambda text: None) if only else print)
    save(fresh)
    print(len(fresh["courses"]), "courses", {k: v["count"] for k, v in fresh["sources"].items()})
