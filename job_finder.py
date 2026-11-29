import json, os, re, hashlib, html
from datetime import datetime, timezone
from urllib.parse import urljoin
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup

# Broad official-portal monitoring; not an exhaustive vacancy feed.
SOURCES = [
    {"name":"Kerala PSC","url":"https://www.keralapsc.gov.in/","base":"https://www.keralapsc.gov.in","kind":"Kerala State"},
    {"name":"Kerala Scheduled Caste Development Department","url":"https://scdd.kerala.gov.in/","base":"https://scdd.kerala.gov.in","kind":"Kerala State SC Development"},
    {"name":"Kerala High Court Main Site","url":"https://highcourt.kerala.gov.in/","base":"https://highcourt.kerala.gov.in","kind":"Kerala State"},
    {"name":"Kerala High Court Recruitment Portal","url":"https://hckrecruitment.keralacourts.in/","base":"https://hckrecruitment.keralacourts.in","kind":"Kerala State"},
    {"name":"Kerala Employment","url":"https://employment.kerala.gov.in/","base":"https://employment.kerala.gov.in","kind":"Kerala State"},
    {"name":"SSC","url":"https://ssc.gov.in/","base":"https://ssc.gov.in","kind":"Central"},
    {"name":"SSC Karnataka-Kerala Region","url":"https://ssckkr.gov.in/","base":"https://ssckkr.gov.in","kind":"Central"},
    {"name":"UPSC Recruitment Tests","url":"https://cms.upsc.gov.in/recruitment-tests/notice/","base":"https://cms.upsc.gov.in","kind":"Central"},
    {"name":"UPSC What's New","url":"https://upsc.gov.in/whats-new","base":"https://upsc.gov.in","kind":"Central"},
    {"name":"Railway RRB Apply","url":"https://www.rrbapply.gov.in/","base":"https://www.rrbapply.gov.in","kind":"Central"},
    {"name":"Railway Recruitment Boards","url":"https://rrb.indianrailways.gov.in/","base":"https://rrb.indianrailways.gov.in","kind":"Central"},
    {"name":"India Post Recruitments","url":"https://www.indiapost.gov.in/vacancies/recruitments?hl=en-US","base":"https://www.indiapost.gov.in","kind":"Central"},
    {"name":"India Post GDS","url":"https://www.indiapost.gov.in/gdsonlineengagement","base":"https://www.indiapost.gov.in","kind":"Central"},
    {"name":"IBPS","url":"https://www.ibps.in/","base":"https://www.ibps.in","kind":"Public Sector Banks"},
    {"name":"SBI Careers","url":"https://sbi.co.in/web/careers/current-openings","base":"https://sbi.co.in","kind":"Public Sector Banks"},
    {"name":"RBI Opportunities","url":"https://opportunities.rbi.org.in/scripts/vacancies.aspx","base":"https://opportunities.rbi.org.in","kind":"Statutory Institution"},
    {"name":"NABARD Careers","url":"https://www.nabard.org/careers-notices1.aspx?cid=693&id=26","base":"https://www.nabard.org","kind":"Statutory Institution"},
    {"name":"LIC Careers","url":"https://licindia.in/careers","base":"https://licindia.in","kind":"Public Sector Insurance"},
    {"name":"Employment News All Jobs","url":"https://employmentnews.gov.in/newemp/AllJobs.aspx?k=All","base":"https://employmentnews.gov.in","kind":"Central Government"},
    {"name":"ISRO Careers","url":"https://www.isro.gov.in/Careers.html","base":"https://www.isro.gov.in","kind":"Central"},
    {"name":"DRDO","url":"https://www.drdo.gov.in/","base":"https://www.drdo.gov.in","kind":"Central"},
    {"name":"ESIC","url":"https://www.esic.gov.in/recruitments","base":"https://www.esic.gov.in","kind":"Central"},
    {"name":"Department of Financial Services","url":"https://financialservices.gov.in/vacancies","base":"https://financialservices.gov.in","kind":"Central Government"},
    {"name":"Food Corporation of India","url":"https://fci.gov.in/recruitment","base":"https://fci.gov.in","kind":"Central PSU"},
    {"name":"SEBI Vacancies","url":"https://www.sebi.gov.in/sebiweb/about/AboutAction.do?doVacancies=yes","base":"https://www.sebi.gov.in","kind":"Statutory Institution"},
    {"name":"NITI Aayog Recruitment","url":"https://www.niti.gov.in/work-niti/vacancy-circular","base":"https://www.niti.gov.in","kind":"Central Government"},
    {"name":"ITPO Careers","url":"https://www.itpo.gov.in/career-at-itpo","base":"https://www.itpo.gov.in","kind":"Central PSU"},
    {"name":"National Career Service Government Vacancies","url":"https://www.ncs.gov.in/pages/govt-job-vacancies.aspx","base":"https://www.ncs.gov.in","kind":"Central Government"},
    {"name":"Kerala Devaswom Recruitment Board","url":"https://kdrb.kerala.gov.in/","base":"https://kdrb.kerala.gov.in","kind":"Kerala State"},
    {"name":"Kerala Co-operative Service Examination Board","url":"https://keralacseb.kerala.gov.in/","base":"https://keralacseb.kerala.gov.in","kind":"Kerala State"},
    {"name":"Kerala University Careers","url":"https://www.keralauniversity.ac.in/career","base":"https://www.keralauniversity.ac.in","kind":"Kerala State University"},
    {"name":"Kerala Agricultural University","url":"https://kau.in/recruitment","base":"https://kau.in","kind":"Kerala State University"},
    {"name":"Kerala Public Sector Undertakings","url":"https://industry.kerala.gov.in/index.php/psus","base":"https://industry.kerala.gov.in","kind":"Kerala State PSU"},
    {"name":"EPFO Recruitment","url":"https://www.epfindia.gov.in/site_en/Recruitments.php","base":"https://www.epfindia.gov.in","kind":"Central"},
    {"name":"AIIMS Recruitment","url":"https://www.aiimsexams.ac.in/","base":"https://www.aiimsexams.ac.in","kind":"Central"},
    {"name":"NTA Recruitment Notices","url":"https://nta.ac.in/NoticeBoardArchive","base":"https://nta.ac.in","kind":"Central"},
    {"name":"C-DAC Careers","url":"https://www.cdac.in/index.aspx?id=job","base":"https://www.cdac.in","kind":"Central Autonomous Institution"}
]
EXCLUDE_HINTS = re.compile(r"\b(shortlisted|short list|response sheet|answer key|admit card|hall ticket|call letter|interview|result|ranked list|exam held|objection redressal|provisional list|final list)\b", re.I)
ROLE_HINTS = re.compile(
    r"\b(clerk|ldc|lower division|assistant|attendant|office attendant|last grade|peon|process server|record assistant|village field assistant|data entry|typist|computer|"
    r"operator|mts|multi tasking|chsl|ntpc|level[- ]?1|group[- ]?d|peon|helper|"
    r"support staff|watchman|security guard|fireman|cleaner|sweeper|office helper|junior assistant|library assistant|receptionist|gds|gramin dak|"
    r"branch postmaster|abpm|postman|mail guard|postal assistant|apprentice|"
    r"tradesman|constable|forest guard|driver|stenographer|selection post|"
    r"technician|lab assistant|staff nurse)\b", re.I
)
# Broad second-pass terms intentionally include generic recruitment notices too.
# This favors recall over precision; every result must be checked in its official notice.
RECRUITMENT_HINTS = re.compile(
    r"\b(recruitment|vacanc(?:y|ies)|notification|advertisement|apply online|"
    r"applications? invited|engagement|appointment|direct recruitment|"
    r"career opportunities|job openings|selection process|employment notice)\b", re.I
)
SESSION = requests.Session()
retry_policy = Retry(total=3, connect=3, read=3, status=3, backoff_factor=1.5,
    status_forcelist=(429, 500, 502, 503, 504),
    allowed_methods=frozenset(["GET", "POST"]), respect_retry_after_header=True)
adapter = HTTPAdapter(max_retries=retry_policy)
SESSION.mount("https://", adapter)
SESSION.mount("http://", adapter)
SESSION.headers.update({"User-Agent":"AkhilGovtJobTracker/1.3 (official recruitment notice monitor; low-frequency requests)"})

def classify_sc_notice(text):
    """Classify only explicit SC-focused wording; never infer SC eligibility from general reservation."""
    t = " ".join(text.lower().replace("scheduled caste", "sc").split())
    if re.search(r"\b(sc only|only for sc|sc candidates only|special recruitment (?:for )?sc|sc special recruitment)\b", t):
        return "SC_ONLY"
    if re.search(r"\b(sc/st|sc & st|sc and st|special recruitment.*sc.*st|backlog.*sc|sc.*backlog)\b", t):
        return "SC_ST_OR_BACKLOG"
    if re.search(r"\b(sc reservation|reserved for sc|reservation for sc)\b", t):
        return "SC_RESERVATION_MENTIONED"
    return "CHECK_NOTIFICATION"

def telegram_eligibility_match(job):
    """
    Conservative alert gate for this user's current profile:
    SSLC passed, +2 still in progress, 6-month DTP diploma, SC category,
    no driving licence. If the scraped notice title does not explicitly
    establish an SSLC-level SC/reserved opening, do not send a Telegram alert.
    This intentionally prefers missed alerts over misleading eligibility claims.
    """
    title = job.get("title", "").lower()
    sc_status = job.get("sc_classification")
    has_sslc_level = bool(re.search(r"\\b(sslc|10th|tenth|matriculation)\\b", title))
    has_sc_signal = sc_status in {"SC_ONLY", "SC_ST_OR_BACKLOG", "SC_RESERVATION_MENTIONED"}
    disqualifying = re.search(
        r"\\b(plus ?two|higher secondary|degree|graduate|post ?graduate|engineering|"
        r"b\\.?tech|diploma in (?!dtp)|iti|heavy vehicle|driving licence|driver|"
        r"constable driver|experience required)\\b", title
    )
    return has_sslc_level and has_sc_signal and not disqualifying

def get_jobs():
    jobs, errors = [], []
    for source in SOURCES:
        try:
            response = SESSION.get(source["url"], timeout=25)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            found = set()
            for a in soup.select("a[href]"):
                parent_text = " ".join(a.parent.get_text(" ", strip=True).split()) if a.parent else ""
                link_text = " ".join(a.get_text(" ", strip=True).split())
                # Parent/card text already includes link text on most portals; avoid duplication.
                title = parent_text if parent_text and link_text.lower() in parent_text.lower() else " ".join((link_text + " " + parent_text).split())
                href = urljoin(source["base"], a.get("href", ""))
                if not title or len(title) < 4 or not (ROLE_HINTS.search(title) or RECRUITMENT_HINTS.search(title)) or EXCLUDE_HINTS.search(title):
                    continue
                if not href.startswith("https://") or href in found:
                    continue
                if any(x in href.lower() for x in ("facebook.com", "instagram.com", "youtube.com", "twitter.com")):
                    continue
                found.add(href)
                # Trim repeated adjacent title fragments caused by anchor + parent text.
                words = title.split()
                half = len(words) // 2
                if len(words) > 8 and words[:half] == words[half:]:
                    title = " ".join(words[:half])
                digest = hashlib.sha256((source["name"]+title+href).encode()).hexdigest()[:14]
                jobs.append({
                    "id":digest, "authority":source["name"], "title":title[:180],
                    "url":href, "source_page":source["url"], "category":source["kind"],
                    "status":"Possible notice — verify official notification before applying",
                    "sc_classification":classify_sc_notice(title),
                    "eligibility":"Not verified. Check qualification, age cutoff, SC reservation/relaxation, domicile, physical standards, fee and last date in the official notice.",
                    "checked_at":datetime.now(timezone.utc).isoformat()
                })
        except Exception as exc:
            errors.append({"source":source["name"],"error":str(exc)[:240]})
    unique = {j["id"]: j for j in jobs}
    return list(unique.values()), errors

def send_telegram(message):
    token, chat_id = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        raise RuntimeError("Missing Telegram GitHub secrets")
    r = SESSION.post(f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id":chat_id,"text":message,"parse_mode":"HTML","disable_web_page_preview":True}, timeout=20)
    r.raise_for_status()
    if not r.json().get("ok"):
        raise RuntimeError("Telegram API rejected the message")

def main():
    jobs, errors = get_jobs()
    os.makedirs("docs", exist_ok=True)
    output = {
        "updated_at":datetime.now(timezone.utc).isoformat(),
        "jobs":jobs,
        "source_errors":errors,
        "sources_checked":len(SOURCES),
        "notice":"Dashboard may show broad possible notices. Telegram sends only when the scraped title explicitly indicates SSLC/10th-level eligibility and an SC reservation signal, with obvious higher-qualification/licence roles excluded. This conservative title-based filter can miss suitable notices and cannot verify full PDF conditions; always check the official notice before applying."
    }
    with open("docs/jobs.json","w",encoding="utf-8") as f:
        json.dump(output,f,ensure_ascii=False,indent=2)
    old = set()
    try:
        with open("seen_ids.json",encoding="utf-8") as f: old=set(json.load(f))
    except (OSError, ValueError): pass
    new = [j for j in jobs if j["id"] not in old and telegram_eligibility_match(j)]
    if new:
        for j in new:
            # Clean, professional Telegram alert with minimal decoration.
            authority = html.escape(" ".join(j["authority"].split()))
            title = html.escape(" ".join(j["title"].split())[:140])
            category = html.escape(j["category"])
            sc_label = {"SC_ONLY":"SC-only recruitment","SC_ST_OR_BACKLOG":"SC/ST or backlog notice","SC_RESERVATION_MENTIONED":"SC reservation mentioned","CHECK_NOTIFICATION":"SC eligibility: check official notice"}.get(j.get("sc_classification"), "SC eligibility: check official notice")
            sc_label = html.escape(sc_label)
            notice_url = html.escape(j["url"], quote=True)
            card = [
                "GOVERNMENT JOB ALERT",
                "",
                f"<b>{title}</b>",
                f"{authority} | {category}",
                f"<b>SC status:</b> {sc_label}",
                "",
                f"<a href=\"{notice_url}\">View official notification →</a>",
                "",
                "<b>Check before applying</b>",
                "Qualification · Age limit · Reservation/relaxation",
                "Application fee · Last date",
                "",
                f"<a href=\"https://akhilesdf6.github.io/akhil-govt-job-tracker/\">Job tracker dashboard</a>",
                "",
                "<i>Matched SSLC-level + SC title filter. Confirm age, exact qualification, certificate, deadline and full PDF conditions in the official notice before applying.</i>"
            ]
            send_telegram("\n".join(card))
    with open("seen_ids.json","w",encoding="utf-8") as f:
        json.dump(sorted(old|{j["id"] for j in jobs if telegram_eligibility_match(j)}),f)
    print(f"Checked {len(SOURCES)} official portals; collected {len(jobs)} possible notices; {len(new)} new; {len(errors)} source errors.")
    for e in errors: print("SOURCE ERROR:",e)

if __name__=="__main__":
    main()
