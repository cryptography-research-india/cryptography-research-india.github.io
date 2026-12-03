#!/usr/bin/env python3
"""
Fetches the IACR ePrint Archive's recent-papers RSS feed and matches papers
against CRIYPT's own researcher directory, writing matches to
_data/recent_papers.yml for the homepage's "Recent Papers" section.

It also maintains _data/papers.yml, an append-only archive of every matched
paper (People *and* Emerging Researchers), enriched with abstract, licence,
PDF and BibTeX from the Open Cryptology ePrint mirror API
(https://opencryptology.org/llms.txt). The mirror asks for a crawl delay of
5s, so requests are spaced out and only papers not yet archived (or archived
without a PDF, at most once per run) are fetched.

Matching is deliberately strict (exact, case/accent-insensitive full-name
match) rather than fuzzy — with a small, known list of researchers, a
missed match is a far better failure mode than misattributing a paper to
the wrong person on a public page.
"""
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
NAMES_FILE = REPO_ROOT / "_data" / "names-people.yml"
EMERGING_FILE = REPO_ROOT / "_data" / "grad-postdocs.yml"
OUTPUT_FILE = REPO_ROOT / "_data" / "recent_papers.yml"
ARCHIVE_FILE = REPO_ROOT / "_data" / "papers.yml"
MIRROR_API = "https://opencryptology.org/api/papers/{id}"
MIRROR_DELAY_SECONDS = 6  # robots.txt asks for Crawl-delay: 5
MAX_PDF_RETRIES = 25      # cap on "missing PDF" re-checks per run
FEED_URL = "https://eprint.iacr.org/rss/rss.xml?order=recent"
USER_AGENT = (
    "CRIYPT-site-bot/1.0 "
    "(+https://github.com/cryptography-research-india/cryptography-research-india.github.io)"
)
MAX_PAPERS = 30


def slugify(name):
    slug = name.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def normalize(name):
    # Fold accents (e.g. "e" with acute -> "e") and collapse whitespace so
    # minor encoding differences between the site's data and ePrint's don't
    # cause a false negative.
    nfkd = unicodedata.normalize("NFKD", name)
    ascii_name = nfkd.encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"\s+", " ", ascii_name).strip().lower()
    # Honorifics occasionally appear in submitted names ("Dr. X") but never
    # in ePrint author lists.
    return re.sub(r"^(dr|prof)\.?\s+", "", name)


def load_researchers(path=NAMES_FILE, list_name="people"):
    with open(path, encoding="utf-8") as f:
        people = yaml.safe_load(f) or []
    researchers = []
    for person in people:
        name = person.get("name") if isinstance(person, dict) else None
        if not name:
            continue
        researchers.append({
            "name": name,
            "slug": slugify(name),
            "normalized": normalize(name),
            "list": list_name,
        })
    return researchers


def load_directory():
    """Map normalized name -> researcher, across People and Emerging.

    People win if a name somehow appears in both lists."""
    directory = {}
    for r in load_researchers(EMERGING_FILE, "emerging"):
        directory[r["normalized"]] = r
    for r in load_researchers(NAMES_FILE, "people"):
        directory[r["normalized"]] = r
    return directory


def fetch_feed():
    req = urllib.request.Request(FEED_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def parse_pubdate(raw):
    try:
        return parsedate_to_datetime(raw).date().isoformat()
    except Exception:
        return None


def parse_items(xml_bytes):
    root = ET.fromstring(xml_bytes)
    items = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_raw = (item.findtext("pubDate") or "").strip()
        # The feed's <link> ends up as a bare href on the homepage — reject
        # anything that isn't a plain http(s) URL (e.g. a javascript: URI)
        # rather than trusting IACR's feed content unconditionally.
        if not title or not link or not re.match(r"^https?://", link, re.IGNORECASE):
            continue
        creators = []
        for child in item:
            # Match by local tag name so this doesn't depend on getting the
            # exact Dublin Core namespace URI right.
            local_tag = child.tag.rsplit("}", 1)[-1]
            if local_tag == "creator" and child.text:
                creators.append(child.text.strip())
        items.append({
            "title": title,
            "url": link,
            "date": parse_pubdate(pub_raw),
            "raw_authors": creators,
        })
    return items


def match_papers(items, researchers):
    by_normalized = {r["normalized"]: r for r in researchers}
    matched = []
    for item in items:
        authors = []
        matched_names = []
        for raw_author in item["raw_authors"]:
            r = by_normalized.get(normalize(raw_author))
            if r:
                authors.append({"name": raw_author, "slug": r["slug"]})
                if r["name"] not in matched_names:
                    matched_names.append(r["name"])
            else:
                authors.append({"name": raw_author, "slug": None})
        if matched_names:
            matched.append({
                "title": item["title"],
                "url": item["url"],
                "date": item["date"],
                "authors": authors,
                "matched_names": matched_names,
            })
    return matched


def write_output(matched):
    matched.sort(key=lambda p: p["date"] or "", reverse=True)
    matched = matched[:MAX_PAPERS]
    header = (
        "# Recent papers by CRIYPT-listed researchers.\n"
        "# Auto-generated by fetch-recent-papers.yml from the IACR ePrint\n"
        "# Archive — do not edit by hand, this file is regenerated wholesale\n"
        "# on every scheduled run.\n"
    )
    body = yaml.safe_dump(matched, allow_unicode=True, sort_keys=False, default_flow_style=False)
    OUTPUT_FILE.write_text(header + body, encoding="utf-8")


# ---------------------------------------------------------------------------
# Append-only archive (_data/papers.yml)
# ---------------------------------------------------------------------------

EPRINT_ID_RE = re.compile(r"(\d{4})/(\d+)/?$")
_last_mirror_request = [0.0]


def eprint_id_from_url(url):
    m = EPRINT_ID_RE.search((url or "").strip())
    return f"{m.group(1)}/{m.group(2)}" if m else None


def id_sort_key(paper_id):
    year, num = paper_id.split("/")
    return (int(year), int(num))


def fetch_mirror(paper_id):
    """Fetch one paper's metadata from the Open Cryptology mirror.

    Returns the decoded JSON dict, or None on any failure. Requests are
    spaced at least MIRROR_DELAY_SECONDS apart to honour the mirror's
    crawl delay."""
    wait = _last_mirror_request[0] + MIRROR_DELAY_SECONDS - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    url = MIRROR_API.format(id=paper_id)
    req = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data if isinstance(data, dict) else None
    except (urllib.error.URLError, OSError, ValueError) as exc:
        print(f"  ! mirror fetch failed for {paper_id}: {exc}", file=sys.stderr)
        return None
    finally:
        _last_mirror_request[0] = time.monotonic()


def _http_url(value):
    if isinstance(value, str) and re.match(r"^https?://", value.strip(), re.IGNORECASE):
        return value.strip()
    return None


def _clean_text(value):
    if not isinstance(value, str):
        return None
    text = re.sub(r"</?[a-zA-Z][a-zA-Z0-9]*(\s[^<>]*)?/?>", "", value)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n\s*", "\n\n", text).strip()
    return text or None


def _author_names(raw):
    names = []
    for a in raw or []:
        if isinstance(a, str):
            name = a
        elif isinstance(a, dict):
            name = a.get("name") or " ".join(
                x for x in (a.get("first"), a.get("last")) if x
            )
        else:
            name = None
        if name and name.strip():
            names.append(re.sub(r"\s+", " ", name).strip())
    return names


def make_bibtex(paper):
    year = paper["id"].split("/")[0]
    authors = " and ".join(a["name"] for a in paper["authors"])
    return (
        f"@misc{{cryptoeprint:{paper['id']},\n"
        f"      author = {{{authors}}},\n"
        f"      title = {{{paper['title']}}},\n"
        f"      howpublished = {{Cryptology {{ePrint}} Archive, Paper {paper['id']}}},\n"
        f"      year = {{{year}}},\n"
        f"      url = {{{paper['eprint_url']}}}\n"
        f"}}"
    )


def build_entry(paper_id, fallback, api):
    """Build an archive entry from mirror JSON (may be None) plus fallback
    data from the RSS feed / git history (title, date, author names)."""
    api = api or {}
    title = _clean_text(api.get("title")) or fallback.get("title") or ""
    dates = api.get("dates") if isinstance(api.get("dates"), dict) else {}
    submitted = dates.get("submitted")
    date = (submitted[:10] if isinstance(submitted, str) and
            re.match(r"^\d{4}-\d{2}-\d{2}", submitted) else fallback.get("date"))
    names = _author_names(api.get("authors")) or list(fallback.get("author_names") or [])
    lic = api.get("license") if isinstance(api.get("license"), dict) else None
    license_out = None
    if lic and (lic.get("code") or lic.get("label")):
        license_out = {
            "code": lic.get("code"),
            "label": lic.get("label"),
            "url": _http_url(lic.get("url")),
        }
    pdf = api.get("pdf") if isinstance(api.get("pdf"), dict) else None
    entry = {
        "id": paper_id,
        "slug": paper_id.replace("/", "-"),
        "title": title,
        "date": date,
        "authors": [{"name": n, "slug": None, "list": None} for n in names],
        "abstract": _clean_text(api.get("abstract")),
        "category": _clean_text(api.get("category")),
        "license": license_out,
        "eprint_url": f"https://eprint.iacr.org/{paper_id}",
        "mirror_url": _http_url(api.get("url")),
        "pdf_url": _http_url(pdf.get("url")) if pdf else None,
        "bibtex": api.get("bibtex").strip() if isinstance(api.get("bibtex"), str) and api.get("bibtex").strip() else None,
        "withdrawn": bool(api.get("withdrawn") or dates.get("withdrawn")),
    }
    return entry


def merge_entry(existing, fresh):
    """Fill gaps in an existing archive entry from a fresh fetch, without
    overwriting anything already recorded (except the withdrawn flag,
    which can only flip to true)."""
    for key, value in fresh.items():
        if key == "withdrawn":
            existing["withdrawn"] = bool(existing.get("withdrawn")) or value
        elif key == "authors":
            if not existing.get("authors") and value:
                existing["authors"] = value
        elif existing.get(key) in (None, "") and value not in (None, ""):
            existing[key] = value
    return existing


def resolve_authors(entry, directory):
    for a in entry.get("authors") or []:
        r = directory.get(normalize(a.get("name") or ""))
        a["slug"] = r["slug"] if r else None
        a["list"] = r["list"] if r else None
    if not entry.get("bibtex"):
        entry["bibtex"] = make_bibtex(entry)
    return entry


def has_match(entry):
    return any(a.get("slug") for a in entry.get("authors") or [])


def load_archive():
    if not ARCHIVE_FILE.exists():
        return {}
    with open(ARCHIVE_FILE, encoding="utf-8") as f:
        entries = yaml.safe_load(f) or []
    return {e["id"]: e for e in entries if isinstance(e, dict) and e.get("id")}


ARCHIVE_KEYS = ["id", "slug", "title", "date", "authors", "abstract", "category",
                "license", "eprint_url", "mirror_url", "pdf_url", "bibtex", "withdrawn"]


class _ArchiveDumper(yaml.SafeDumper):
    pass


def _str_representer(dumper, value):
    # Multi-line strings (BibTeX, long abstracts) as readable literal blocks.
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


_ArchiveDumper.add_representer(str, _str_representer)


def write_archive(archive, directory):
    entries = []
    for entry in archive.values():
        resolve_authors(entry, directory)
        entry["date"] = str(entry["date"]) if entry.get("date") else None
        entries.append({k: entry.get(k) for k in ARCHIVE_KEYS})
    entries.sort(key=lambda e: (e["date"] or "", id_sort_key(e["id"])), reverse=True)
    header = (
        "# Archive of papers by CRIYPT-listed researchers (People and Emerging\n"
        "# Researchers). Auto-generated by fetch-recent-papers.yml from the IACR\n"
        "# ePrint Archive, enriched via the Open Cryptology mirror API.\n"
        "# APPEND-ONLY: entries are never removed by the bot; author slugs/lists\n"
        "# are re-resolved on every run. Sorted newest first.\n"
    )
    body = yaml.dump(entries, Dumper=_ArchiveDumper, allow_unicode=True,
                     sort_keys=False, default_flow_style=False, width=1000)
    ARCHIVE_FILE.write_text(header + body, encoding="utf-8")
    return entries


def update_archive(archive, candidates, directory, retry_missing_pdf=True):
    """candidates: {id: fallback dict with title/date/author_names}.

    New ids are fetched from the mirror and added; existing entries lacking
    a pdf_url are re-checked once (capped by MAX_PDF_RETRIES)."""
    added, failed = [], []
    for paper_id in sorted(candidates, key=id_sort_key, reverse=True):
        if paper_id in archive:
            continue
        api = fetch_mirror(paper_id)
        if api is None:
            failed.append(paper_id)
        archive[paper_id] = build_entry(paper_id, candidates[paper_id], api)
        added.append(paper_id)
    if retry_missing_pdf:
        retries = [pid for pid, e in archive.items()
                   if pid not in added and not e.get("pdf_url") and not e.get("withdrawn")]
        for paper_id in sorted(retries, key=id_sort_key, reverse=True)[:MAX_PDF_RETRIES]:
            api = fetch_mirror(paper_id)
            if api is None:
                failed.append(paper_id)
                continue
            fallback = {"title": archive[paper_id].get("title"),
                        "date": archive[paper_id].get("date")}
            merge_entry(archive[paper_id], build_entry(paper_id, fallback, api))
    return added, failed


def main():
    researchers = load_researchers()
    xml_bytes = fetch_feed()
    items = parse_items(xml_bytes)
    matched = match_papers(items, researchers)
    write_output(matched)

    print(f"Checked {len(items)} recent papers against {len(researchers)} researchers.")
    print(f"Matched {len(matched)} paper(s):")
    for p in matched:
        print(f"  - {p['title']!r} -- {', '.join(p['matched_names'])} ({p['url']})")

    # Archive: anything in the feed with a People *or* Emerging author.
    directory = load_directory()
    candidates = {}
    for item in items:
        paper_id = eprint_id_from_url(item["url"])
        if not paper_id:
            continue
        if any(normalize(a) in directory for a in item["raw_authors"]):
            candidates[paper_id] = {
                "title": item["title"],
                "date": item["date"],
                "author_names": item["raw_authors"],
            }
    archive = load_archive()
    added, failed = update_archive(archive, candidates, directory)
    entries = write_archive(archive, directory)
    print(f"Archive: {len(entries)} paper(s), {len(added)} new.")
    if failed:
        print(f"Mirror lookups failed for: {', '.join(failed)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
