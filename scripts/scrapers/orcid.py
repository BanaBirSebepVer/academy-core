#!/usr/bin/env python3
"""
ORCID & Crossref Multilingual Publication Scraper Module
Location: scripts/scrapers/orcid.py
-----------------------------------------------------------------------------
- Reads `socials.orcid` (or `orcid`) from `_data/person.yml`.
- When ORCID is set: fetches public works from ORCID + Crossref, creates/updates
  publication Markdown files across ALL configured language directories
  (`_publications/<lang>/`), and prunes stale scraped entries no longer on ORCID.
- When ORCID is removed/empty: `BaseScraper.run()` automatically deletes all
  files tagged `scraped_by: "orcid"` across all language folders while leaving
  manually authored publications untouched.
"""

import html
import json
from pathlib import Path
import re
import ssl
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from .base import BaseScraper, ScraperContext, parse_front_matter

ORCID_WORKS_URL = "https://pub.orcid.org/v3.0/{orcid}/works"
ORCID_WORK_DETAIL_URL = "https://pub.orcid.org/v3.0/{orcid}/work/{put_code}"
CROSSREF_API_URL = "https://api.crossref.org/works/{doi}"

ENTRY_TYPE_MAP = {
    "journal-article": ("article", "Journal Article"),
    "proceedings-article": ("inproceedings", "Conference Paper"),
    "conference-paper": ("inproceedings", "Conference Paper"),
    "book-chapter": ("incollection", "Book Chapter"),
    "book": ("book", "Book"),
    "edited-book": ("book", "Edited Book"),
    "dissertation": ("phdthesis", "Dissertation / Thesis"),
    "dissertation-thesis": ("phdthesis", "Dissertation / Thesis"),
    "supervised-student-publication": ("mastersthesis", "Thesis"),
    "report": ("techreport", "Technical Report"),
    "working-paper": ("techreport", "Working Paper"),
    "preprint": ("preprint", "Preprint"),
    "posted-content": ("preprint", "Preprint"),
    "dataset": ("misc", "Dataset"),
}


def extract_orcid_id(raw_val) -> str | None:
    if not raw_val:
        return None
    text = str(raw_val).strip()
    if not text or re.search(r"0000-000[0-9Xx]-[Xx]{4}-[Xx]{4}", text):
        return None
    m = re.search(r"\b(0000-\d{4}-\d{4}-[\dXx]{4})\b", text)
    if not m:
        return None
    val = m.group(1).upper()
    if val.startswith("0000-0000-0000-0000"):
        return None
    return val


def normalize_doi(doi_str) -> str:
    if not doi_str:
        return ""
    doi = str(doi_str).strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
    doi = re.sub(r"^doi:\s*", "", doi, flags=re.IGNORECASE)
    return doi.strip().lower()


def slugify(text: str) -> str:
    tr_map = str.maketrans("ğüşıöçĞÜŞİÖÇ", "gusiocGUSIOC")
    text = str(text).translate(tr_map)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    text = re.sub(r"[-\s]+", "-", text)
    return text[:65].rstrip("-")


def clean_html_text(raw) -> str:
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", str(raw))
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def fetch_json(url: str, timeout: int = 15) -> dict | None:
    headers = {
        "Accept": "application/json",
        "User-Agent": "Academy-Jekyll/2.0 (https://github.com/BanaBirSebepVer/Academy)",
    }
    try:
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        ctx = ssl.create_default_context()

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


class OrcidScraper(BaseScraper):
    name = "orcid"
    collection_dir_name = "_publications"

    def get_source_key(self, ctx: ScraperContext) -> str | None:
        socials = ctx.person.get("socials") if isinstance(ctx.person.get("socials"), dict) else {}
        raw = socials.get("orcid") if "orcid" in socials else ctx.person.get("orcid")
        return extract_orcid_id(raw)

    def _collect_manual_publications(self, ctx: ScraperContext) -> tuple[set[str], set[str]]:
        """Collects normalized DOIs and title slugs of manually authored publications."""
        manual_dois: set[str] = set()
        manual_slugs: set[str] = set()
        for _lang, ldir in ctx.get_collection_lang_dirs(self.collection_dir_name, create=False).items():
            if not ldir.is_dir():
                continue
            for md_file in ldir.glob("*.md"):
                if md_file.name.lower() in ("template.md", "readme.md"):
                    continue
                fm = parse_front_matter(md_file)
                if str(fm.get("scraped_by", "")).strip() == self.name:
                    continue
                d = normalize_doi(fm.get("doi"))
                if d:
                    manual_dois.add(d)
                t = slugify(fm.get("title", ""))
                if t:
                    manual_slugs.add(t)
        return manual_dois, manual_slugs

    def _parse_crossref(self, doi: str, crossref_data: dict) -> dict:
        msg = crossref_data.get("message", {})
        raw_title = (msg.get("title") or [""])[0]
        title = html.unescape(str(raw_title)).strip() or "Untitled Publication"

        authors = []
        for a in msg.get("author", []):
            given = a.get("given", "").strip()
            family = a.get("family", "").strip()
            if given and family:
                authors.append(f"{given} {family}")
            elif family:
                authors.append(family)
            elif a.get("name"):
                authors.append(str(a["name"]).strip())

        container = msg.get("container-title") or [""]
        journal = html.unescape(str(container[0])).strip() if container else ""

        pub_date_parts = None
        for date_key in ("published-print", "published-online", "issued", "created"):
            parts = (msg.get(date_key, {}).get("date-parts") or [[]])[0]
            if parts:
                pub_date_parts = parts
                break

        year = "2026"
        date_str = "2026-01-01"
        if pub_date_parts:
            year = str(pub_date_parts[0])
            month = f"{int(pub_date_parts[1]):02d}" if len(pub_date_parts) >= 2 else "01"
            day = f"{int(pub_date_parts[2]):02d}" if len(pub_date_parts) >= 3 else "01"
            date_str = f"{year}-{month}-{day}"

        ctype = str(msg.get("type", "")).strip().lower()
        entry_type, type_label = ENTRY_TYPE_MAP.get(ctype, ("article", "Article"))

        return {
            "title": title,
            "authors": authors,
            "journal": journal,
            "publisher": str(msg.get("publisher", "")).strip(),
            "date": date_str,
            "year": year,
            "volume": str(msg.get("volume", "")).strip(),
            "issue": str(msg.get("issue", "")).strip(),
            "pages": str(msg.get("page", "")).strip(),
            "doi": doi,
            "link": f"https://doi.org/{doi}",
            "entryType": entry_type,
            "publication_type": type_label,
            "abstract": clean_html_text(msg.get("abstract", "")),
        }

    def _parse_orcid_work(self, orcid: str, summary: dict, put_code: str | int | None) -> dict:
        detail = None
        if put_code:
            try:
                detail = fetch_json(ORCID_WORK_DETAIL_URL.format(orcid=orcid, put_code=put_code))
            except Exception:
                detail = None

        src = detail or summary
        title = (
            ((src.get("title") or {}).get("title") or {}).get("value")
            or "Untitled Publication"
        )
        journal = ((src.get("journal-title") or {}).get("value")) or ""
        pub_date = src.get("publication-date") or {}
        year = ((pub_date.get("year") or {}).get("value")) or "2026"
        month = ((pub_date.get("month") or {}).get("value")) or "01"
        day = ((pub_date.get("day") or {}).get("value")) or "01"
        date_str = f"{year}-{str(month).zfill(2)}-{str(day).zfill(2)}"

        wtype = str(src.get("type") or "journal-article").strip().lower()
        entry_type, type_label = ENTRY_TYPE_MAP.get(wtype, ("article", "Article"))

        authors = []
        if detail:
            for c in ((detail.get("contributors") or {}).get("contributor")) or []:
                cname = ((c.get("credit-name") or {}).get("value") or "").strip()
                if cname:
                    authors.append(cname)

        ext_url = ((src.get("url") or {}).get("value") or "").strip()
        abstract = clean_html_text(detail.get("short-description") if detail else "")

        return {
            "title": html.unescape(str(title)).strip(),
            "authors": authors,
            "journal": html.unescape(str(journal)).strip(),
            "publisher": "",
            "date": date_str,
            "year": str(year),
            "volume": "",
            "issue": "",
            "pages": "",
            "doi": "",
            "link": ext_url,
            "entryType": entry_type,
            "publication_type": type_label,
            "abstract": abstract,
        }

    def _format_markdown(self, ctx: ScraperContext, meta: dict, lang: str, orcid: str, ref_id: str) -> str:
        author_fallback = ctx.person.get("name") or ctx.config.get("author") or "Author"
        authors = meta.get("authors") or [author_fallback]
        abstract_heading = ctx.ui_label(lang, "abstract", "Abstract")

        lines = [
            "---",
            f"ref: {json.dumps(ref_id)}",
            f"lang: {json.dumps(lang)}",
            'layout: "publication/single"',
            'scraped_by: "orcid"',
            f"scraped_orcid: {json.dumps(orcid)}",
            f'title: {json.dumps(meta["title"], ensure_ascii=False)}',
            f'publication_type: {json.dumps(meta["publication_type"], ensure_ascii=False)}',
            f'type_label: {json.dumps(meta["publication_type"], ensure_ascii=False)}',
            f'entryType: {json.dumps(meta["entryType"])}',
            f'author: {json.dumps(", ".join(authors), ensure_ascii=False)}',
            "authors:",
        ]
        for a in authors:
            lines.append(f"  - {json.dumps(a, ensure_ascii=False)}")

        lines.extend([
            f'journal: {json.dumps(meta.get("journal", ""), ensure_ascii=False)}',
            f'publisher: {json.dumps(meta.get("publisher", ""), ensure_ascii=False)}',
            f'volume: {json.dumps(meta.get("volume", ""))}',
            f'issue: {json.dumps(meta.get("issue", ""))}',
            f'pages: {json.dumps(meta.get("pages", ""))}',
            f'year: {int(meta["year"]) if str(meta["year"]).isdigit() else json.dumps(meta["year"])}',
            f'date: {json.dumps(meta["date"])}',
            f'doi: {json.dumps(meta.get("doi", ""))}',
            f'link: {json.dumps(meta.get("link", ""))}',
            "---",
        ])

        body = "\n"
        if meta.get("abstract"):
            body = f"\n### {abstract_heading}\n\n{meta['abstract']}\n"
        return "\n".join(lines) + body

    def sync(self, ctx: ScraperContext, source_key: str, dry_run: bool = False) -> int:
        orcid = source_key
        lang_dirs = ctx.get_collection_lang_dirs(self.collection_dir_name, create=not dry_run)
        manual_dois, manual_slugs = self._collect_manual_publications(ctx)

        try:
            orcid_data = fetch_json(ORCID_WORKS_URL.format(orcid=orcid))
        except Exception as exc:
            print(f"[ERROR] Failed to query ORCID API for {orcid}: {exc}", file=sys.stderr)
            return 0

        groups = (orcid_data or {}).get("group", []) if orcid_data else []
        print(f"[ORCID] Retrieved {len(groups)} work group(s) across languages: {', '.join(lang_dirs.keys())}")

        active_scraped_refs: set[str] = set()
        seen_keys: set[str] = set()
        written_files = 0

        for group in groups:
            summaries = group.get("work-summary") or []
            if not summaries:
                continue
            summary = summaries[0]
            put_code = summary.get("put-code")

            doi_raw = ""
            for s in summaries:
                for eid in ((s.get("external-ids") or {}).get("external-id")) or []:
                    if str(eid.get("external-id-type", "")).strip().lower() == "doi":
                        val = str(eid.get("external-id-value", "")).strip()
                        if val:
                            doi_raw = val
                            break
                if doi_raw:
                    break

            norm_d = normalize_doi(doi_raw)
            dedup_key = f"doi:{norm_d}" if norm_d else f"put:{put_code}"
            if dedup_key in seen_keys:
                continue
            seen_keys.add(dedup_key)

            meta = None
            if norm_d:
                if norm_d in manual_dois:
                    print(f"  [SKIP] DOI '{norm_d}' already exists as a manual publication.")
                    continue
                try:
                    encoded_doi = urllib.parse.quote(norm_d, safe="")
                    cr_data = fetch_json(CROSSREF_API_URL.format(doi=encoded_doi))
                    if cr_data and "message" in cr_data:
                        meta = self._parse_crossref(doi_raw, cr_data)
                except Exception as exc:
                    print(f"  [WARN] Crossref lookup failed for {doi_raw} ({exc}); falling back to ORCID.")

            if not meta:
                meta = self._parse_orcid_work(orcid, summary, put_code)

            title_slug = slugify(meta["title"]) or slugify(norm_d) or f"orcid-{put_code}"
            if title_slug in manual_slugs:
                print(f"  [SKIP] '{meta['title']}' already exists as a manual publication.")
                continue

            ref_id = f"{meta['year']}-{title_slug}"
            filename = f"{ref_id}.md"
            active_scraped_refs.add(ref_id)

            for lang, ldir in lang_dirs.items():
                target_path = ldir / filename
                md_text = self._format_markdown(ctx, meta, lang, orcid, ref_id)
                if target_path.is_file() and target_path.read_text(encoding="utf-8") == md_text:
                    continue
                if dry_run:
                    print(f"  [DRY-RUN] Would write -> {target_path.relative_to(ctx.repo_root)}")
                else:
                    ldir.mkdir(parents=True, exist_ok=True)
                    target_path.write_text(md_text, encoding="utf-8")
                    print(f"  [SYNCED] -> {target_path.relative_to(ctx.repo_root)}")
                written_files += 1

        # Prune any previously scraped ORCID files that were removed from the user's ORCID profile
        pruned = self.cleanup(ctx, dry_run=dry_run, keep_refs=active_scraped_refs)
        print(f"[ORCID] Sync complete: {written_files} file(s) updated, {pruned} stale file(s) pruned.")
        return written_files
