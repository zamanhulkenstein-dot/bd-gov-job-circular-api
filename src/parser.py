"""Parsers for Bangladesh government job circular pages (public notices only)."""
import re
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

DATE_RE = re.compile(
    r"\b(\d{1,2}[-/ ](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[-/, ]+\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4})\b",
    re.I,
)
OPENINGS_RE = re.compile(r"Openings?\s*[:\-]?\s*(\d+)", re.I)


def _clean(text):
    return re.sub(r"\s+", " ", text or "").strip()


def parse_alljobs_home(html, base_url="https://alljobs.teletalk.com.bd/"):
    """Extract organization cards: name, openings count, detail/apply link."""
    soup = BeautifulSoup(html, "html.parser")
    results, seen = [], set()
    for heading in soup.find_all(["h2", "h3", "h4", "h5"]):
        name = _clean(heading.get_text(" "))
        if not name or len(name) < 3 or name.lower() in {"government jobs", "private jobs", "browse category"}:
            continue
        container = heading
        for _ in range(5):
            if container.parent is None:
                break
            container = container.parent
            if OPENINGS_RE.search(container.get_text(" ")):
                break
        text = _clean(container.get_text(" "))
        m = OPENINGS_RE.search(text)
        if not m:
            continue
        link = None
        for a in container.find_all("a", href=True):
            href = urljoin(base_url, a["href"])
            if urlparse(href).netloc:
                link = href
                break
        key = (name.lower(), link)
        if key in seen:
            continue
        seen.add(key)
        results.append({
            "organization": name,
            "openings": int(m.group(1)),
            "applyUrl": link,
            "source": "Teletalk Alljobs",
            "sourceUrl": base_url,
            "status": "listed",
        })
    return results


def parse_notice_page(html, page_url):
    """Extract a single official notice page: title, dates, PDF/apply links."""
    soup = BeautifulSoup(html, "html.parser")
    title = ""
    for tag in ("h1", "h2", "title"):
        el = soup.find(tag)
        if el and _clean(el.get_text(" ")):
            title = _clean(el.get_text(" "))
            break
    text = _clean(soup.get_text(" "))
    dates = []
    for d in DATE_RE.findall(text):
        if d not in dates:
            dates.append(d)
    pdfs, links = [], []
    for a in soup.find_all("a", href=True):
        href = urljoin(page_url, a["href"])
        label = _clean(a.get_text(" "))
        if href.lower().split("?")[0].endswith(".pdf"):
            if href not in pdfs:
                pdfs.append(href)
        elif any(k in (label + " " + href).lower() for k in ("apply", "application", "circular", "notice", "teletalk")):
            if href not in links:
                links.append(href)
    return {
        "organization": title,
        "title": title,
        "datesFound": dates[:10],
        "pdfUrls": pdfs[:10],
        "applyUrl": links[0] if links else page_url,
        "relatedLinks": links[:10],
        "source": urlparse(page_url).netloc,
        "sourceUrl": page_url,
        "status": "notice",
    }


def filter_items(items, keywords, max_items):
    if keywords:
        keys = [k.lower() for k in keywords if k.strip()]
        items = [i for i in items if any(k in (i.get("organization", "") + " " + i.get("title", "")).lower() for k in keys)]
    return items[:max_items]


def parse_api_job(job):
    """Map one Teletalk Alljobs published-jobs API item to output schema."""
    vacancy = job.get("vacancy")
    try:
        openings = int(vacancy) if vacancy is not None else None
    except (TypeError, ValueError):
        openings = None
    job_id = job.get("job_primary_id")
    org_id = job.get("organization_id")
    detail = None
    if org_id and job_id:
        detail = f"https://alljobs.teletalk.com.bd/jobs/government/{org_id}?jobId={job_id}"
    return {
        "organization": job.get("org_name") or "",
        "organizationBn": job.get("org_name_bn"),
        "title": job.get("job_title") or "",
        "titleBn": job.get("job_title_bn"),
        "jobId": job.get("job_id"),
        "openings": openings,
        "vacancyNotSpecific": bool(job.get("vacancy_not_specific")),
        "deadline": job.get("deadline_date"),
        "publishedDate": job.get("published_date"),
        "applyUrl": job.get("application_site_url"),
        "detailUrl": detail,
        "jobType": job.get("job_type"),
        "location": job.get("job_location"),
        "salary": job.get("salary"),
        "source": "Teletalk Alljobs",
        "sourceUrl": "https://alljobs.teletalk.com.bd/",
        "status": job.get("status") or "listed",
    }
