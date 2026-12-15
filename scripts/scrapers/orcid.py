#!/usr/bin/env python3
"""
ORCID & Crossref Multilingual Publication Scraper Module
Location: scripts/scrapers/orcid.py
-----------------------------------------------------------------------------
- Reads `socials.orcid` (or `orcid`) from `_data/person.yml`.
- Generates new publication files from `lib/academy_theme/schemas/publication.yml`
  and resolves localized `publication_type` / `type_label` dynamically from
  `_data/locales/<lang>.yml` -> `lib/academy_theme/locales/<lang>.yml` -> raw ORCID type.
- Extracts DOIs from `link` when ORCID leaves the `doi` identifier blank.
- Matches existing files smartly by `scraped_orcid` + (`doi` / `link` / normalized
  `title` + `year` / custom `ref`) and performs non-destructive front-matter merges
  that preserve manual edits, intentionally deleted keys, and Markdown bodies.
"""

from dataclasses import dataclass
from difflib import SequenceMatcher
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

from .base import (
    BaseScraper,
    SchemaTemplate,
    ScraperContext,
    parse_markdown_document,
)

ORCID_WORKS_URL = "https://pub.orcid.org/v3.0/{orcid}/works"
ORCID_WORK_DETAIL_URL = "https://pub.orcid.org/v3.0/{orcid}/work/{put_code}"
CROSSREF_API_URL = "https://api.crossref.org/works/{doi}"

DOI_EXTRACT_RE = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)")

# Language-neutral BibTeX / schema entryType mapping (zero localized labels here)
BIBTEX_ENTRY_TYPE_MAP: dict[str, str] = {
    "journal-article": "article",
    "magazine-article": "article",
    "newspaper-article": "article",
    "review": "article",
    "book-review": "article",
    "proceedings-article": "inproceedings",
    "conference-paper": "inproceedings",
    "conference-abstract": "inproceedings",
    "conference-poster": "inproceedings",
    "book-chapter": "incollection",
    "encyclopedia-entry": "incollection",
    "dictionary-entry": "incollection",
    "reference-entry": "incollection",
    "book": "book",
    "monograph": "book",
    "edited-book": "book",
    "dissertation": "phdthesis",
    "dissertation-thesis": "phdthesis",
    "supervised-student-publication": "mastersthesis",
    "report": "techreport",
    "working-paper": "techreport",
    "preprint": "preprint",
    "posted-content": "preprint",
    "dataset": "misc",
    "data-set": "misc",
    "software": "misc",
    "patent": "misc",
    "standard-and-policy": "misc",
    "translation": "misc",
    "online-resource": "misc",
    "website": "misc",
    "other": "misc",
}

# Language-neutral Crossref -> canonical ORCID work-type slug aliases
WORK_TYPE_ALIASES: dict[str, str] = {
    "proceedings-article": "conference-paper",
    "posted-content": "preprint",
    "monograph": "book",
    "reference-entry": "encyclopedia-entry",
    "data-set": "dataset",
    "website": "online-resource",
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


def extract_doi_from_text(raw_text) -> str:
    """Extracts a clean DOI via `10.\\d{4,9}/[-._;()/:A-Za-z0-9]+` from a URL or string."""
    if not raw_text:
        return ""
    decoded = urllib.parse.unquote(str(raw_text).strip())
    m = DOI_EXTRACT_RE.search(decoded)
    if not m:
        return ""
    candidate = m.group(1).rstrip(".,;/'\"")
    while candidate.endswith(")") and candidate.count("(") < candidate.count(")"):
        candidate = candidate[:-1]
    return candidate


def normalize_doi(doi_str) -> str:
    if not doi_str:
        return ""
    doi = str(doi_str).strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
    doi = re.sub(r"^doi:\s*", "", doi, flags=re.IGNORECASE)
    extracted = extract_doi_from_text(doi)
    return (extracted or doi).strip().lower()


def normalize_url(url_str) -> str:
    if not url_str:
        return ""
    u = urllib.parse.unquote(str(url_str).strip()).lower()
    u = re.sub(r"^https?://(www\.)?", "", u)
    return u.rstrip("/")


def normalize_title(title_str) -> str:
    if not title_str:
        return ""
    tr_map = str.maketrans("ğüşıöçĞÜŞİÖÇ", "gusiocGUSIOC")
    text = html.unescape(str(title_str)).translate(tr_map)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s]", " ", text).lower()
    return re.sub(r"\s+", " ", text).strip()


def slugify(text: str) -> str:
    norm = normalize_title(text)
    slug = re.sub(r"[-\s]+", "-", norm)
    return slug[:65].rstrip("-")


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


@dataclass
class ExistingPublicationRecord:
    path: Path
    fm: dict
    raw_fm: str
    closing_delim: str
    raw_body: str
    scraped_by: str
    scraped_orcid: str
    doi: str
    link: str
    norm_title: str
    year: str
    ref: str
    stem: str


class OrcidScraper(BaseScraper):
    name = "orcid"
    collection_dir_name = "_publications"

    def get_source_key(self, ctx: ScraperContext) -> str | None:
        socials = ctx.person.get("socials") if isinstance(ctx.person.get("socials"), dict) else {}
        raw = socials.get("orcid") if "orcid" in socials else ctx.person.get("orcid")
        return extract_orcid_id(raw)

    def _index_publications(
        self,
        ctx: ScraperContext,
        orcid: str,
        lang_dirs: dict[str, Path],
    ) -> tuple[set[str], set[str], set[str], dict[str, list[ExistingPublicationRecord]]]:
        """
        Indexes all existing `_publications` Markdown files into:
        - manual_dois, manual_links, manual_slugs (never touched or duplicated)
        - scraped_by_lang: `{lang: [ExistingPublicationRecord, ...]}` for smart matching
        """
        manual_dois: set[str] = set()
        manual_links: set[str] = set()
        manual_slugs: set[str] = set()
        scraped_by_lang: dict[str, list[ExistingPublicationRecord]] = {lang: [] for lang in lang_dirs}

        seen_files: set[Path] = set()

        def _process_file(md_file: Path, lang_bucket: str | None) -> None:
            resolved = md_file.resolve()
            if resolved in seen_files:
                return
            seen_files.add(resolved)
            if md_file.name.lower() in ("template.md", "readme.md"):
                return

            fm, raw_fm, closing_delim, raw_body = parse_markdown_document(md_file)
            if not fm and not raw_fm:
                return

            scraped_by = str(fm.get("scraped_by", "")).strip()
            file_orcid = extract_orcid_id(fm.get("scraped_orcid")) or ""
            raw_link = str(fm.get("link", "")).strip()
            raw_doi = str(fm.get("doi", "")).strip() or extract_doi_from_text(raw_link)
            norm_doi = normalize_doi(raw_doi)
            norm_link = normalize_url(raw_link)
            norm_t = normalize_title(fm.get("title", ""))
            t_slug = slugify(fm.get("title", ""))
            year_val = str(fm.get("year", "")).strip()
            if not year_val and fm.get("date"):
                m_yr = re.match(r"^(\d{4})", str(fm.get("date")).strip())
                if m_yr:
                    year_val = m_yr.group(1)

            is_orcid_record = (scraped_by == self.name) or (bool(file_orcid) and file_orcid == orcid)
            if not is_orcid_record:
                if norm_doi:
                    manual_dois.add(norm_doi)
                if norm_link:
                    manual_links.add(norm_link)
                if t_slug:
                    manual_slugs.add(t_slug)
                return

            if lang_bucket is not None:
                scraped_by_lang.setdefault(lang_bucket, []).append(
                    ExistingPublicationRecord(
                        path=md_file,
                        fm=fm,
                        raw_fm=raw_fm,
                        closing_delim=closing_delim,
                        raw_body=raw_body,
                        scraped_by=scraped_by,
                        scraped_orcid=file_orcid,
                        doi=norm_doi,
                        link=norm_link,
                        norm_title=norm_t,
                        year=year_val,
                        ref=str(fm.get("ref", "")).strip(),
                        stem=md_file.stem,
                    )
                )

        for lang, ldir in lang_dirs.items():
            if not ldir.is_dir():
                continue
            for md_file in sorted(ldir.rglob("*.md")):
                _process_file(md_file, lang)

        col_root = ctx.repo_root / self.collection_dir_name
        if col_root.is_dir():
            for md_file in sorted(col_root.glob("*.md")):
                _process_file(md_file, None)

        return manual_dois, manual_links, manual_slugs, scraped_by_lang

    @staticmethod
    def _match_existing_record(
        records: list[ExistingPublicationRecord],
        claimed_paths: set[Path],
        orcid: str,
        meta: dict,
        default_ref_id: str,
    ) -> ExistingPublicationRecord | None:
        """
        Matches an incoming ORCID work to an existing scraped file in the target language
        directory so user-shortened filenames/refs or edited titles never create duplicates.
        """
        work_doi = normalize_doi(meta.get("doi") or extract_doi_from_text(meta.get("link")))
        work_link = normalize_url(meta.get("link"))
        work_title = normalize_title(meta.get("title"))
        work_year = str(meta.get("year", "")).strip()

        candidates = [
            r for r in records
            if r.path.resolve() not in claimed_paths
            and (not r.scraped_orcid or r.scraped_orcid == orcid)
        ]
        if not candidates:
            return None

        # 1. Exact DOI match
        if work_doi:
            for rec in candidates:
                if rec.doi and rec.doi == work_doi:
                    return rec

        # 2. Exact Link match
        if work_link:
            for rec in candidates:
                if rec.link and rec.link == work_link:
                    return rec

        # 3. Exact normalized title + year match
        if work_title:
            for rec in candidates:
                if rec.norm_title and rec.norm_title == work_title:
                    if not work_year or not rec.year or rec.year == work_year:
                        return rec

        # 4. Exact default ref or filename stem match
        for rec in candidates:
            if rec.ref == default_ref_id or rec.stem == default_ref_id:
                return rec

        # 5. Shortened ref/filename prefix or high title similarity (typo fix) within same year
        for rec in candidates:
            same_year = bool(work_year and rec.year and rec.year == work_year)
            if not same_year:
                continue
            if len(rec.stem) >= 12 and default_ref_id.startswith(rec.stem):
                return rec
            if len(rec.ref) >= 12 and default_ref_id.startswith(rec.ref):
                return rec
            if work_title and rec.norm_title:
                if SequenceMatcher(None, rec.norm_title, work_title).ratio() >= 0.88:
                    return rec

        return None

    def _extract_summary_doi_and_url(self, summaries: list[dict]) -> tuple[str, str]:
        """Extracts DOI (or DOI embedded inside external URLs) and fallback URL from ORCID summaries."""
        doi_raw = ""
        fallback_url = ""

        for s in summaries:
            s_url = ((s.get("url") or {}).get("value") or "").strip()
            if s_url and not fallback_url:
                fallback_url = s_url

            for eid in ((s.get("external-ids") or {}).get("external-id")) or []:
                eid_type = str(eid.get("external-id-type", "")).strip().lower()
                eid_val = str(eid.get("external-id-value", "")).strip()
                eid_url = ((eid.get("external-id-url") or {}).get("value") or "").strip()

                if eid_type == "doi" and eid_val:
                    doi_raw = extract_doi_from_text(eid_val) or eid_val
                    break
                if not fallback_url and eid_url:
                    fallback_url = eid_url
            if doi_raw:
                break

        if not doi_raw and fallback_url:
            doi_raw = extract_doi_from_text(fallback_url)

        return doi_raw, fallback_url

    def _parse_crossref(self, doi: str, crossref_data: dict, orcid_work_type: str = "") -> dict:
        msg = crossref_data.get("message", {})
        raw_title = (msg.get("title") or [""])[0]
        title = html.unescape(str(raw_title)).strip() or "Untitled"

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
        raw_work_type = str(orcid_work_type or ctype or "journal-article").strip().lower()
        entry_type = BIBTEX_ENTRY_TYPE_MAP.get(
            raw_work_type,
            BIBTEX_ENTRY_TYPE_MAP.get(ctype, "article"),
        )

        clean_doi = extract_doi_from_text(doi) or doi.strip()
        link = f"https://doi.org/{clean_doi}" if clean_doi else str(msg.get("URL", "")).strip()
        if not clean_doi and link:
            clean_doi = extract_doi_from_text(link)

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
            "doi": clean_doi,
            "link": link,
            "entryType": entry_type,
            "raw_work_type": raw_work_type,
            "abstract": clean_html_text(msg.get("abstract", "")),
        }

    def _parse_orcid_work(
        self,
        orcid: str,
        summary: dict,
        put_code: str | int | None,
        fallback_doi: str = "",
        fallback_url: str = "",
    ) -> dict:
        detail = None
        if put_code:
            try:
                detail = fetch_json(ORCID_WORK_DETAIL_URL.format(orcid=orcid, put_code=put_code))
            except Exception:
                detail = None

        src = detail or summary
        title = (
            ((src.get("title") or {}).get("title") or {}).get("value")
            or "Untitled"
        )
        journal = ((src.get("journal-title") or {}).get("value")) or ""
        pub_date = src.get("publication-date") or {}
        year = ((pub_date.get("year") or {}).get("value")) or "2026"
        month = ((pub_date.get("month") or {}).get("value")) or "01"
        day = ((pub_date.get("day") or {}).get("value")) or "01"
        date_str = f"{year}-{str(month).zfill(2)}-{str(day).zfill(2)}"

        wtype = str(src.get("type") or summary.get("type") or "journal-article").strip().lower()
        entry_type = BIBTEX_ENTRY_TYPE_MAP.get(wtype, "article")

        authors = []
        if detail:
            for c in ((detail.get("contributors") or {}).get("contributor")) or []:
                cname = ((c.get("credit-name") or {}).get("value") or "").strip()
                if cname:
                    authors.append(cname)

        ext_url = (((src.get("url") or {}).get("value") or "").strip()) or fallback_url
        doi_val = fallback_doi.strip()

        if detail and not doi_val:
            for eid in ((detail.get("external-ids") or {}).get("external-id")) or []:
                eid_type = str(eid.get("external-id-type", "")).strip().lower()
                eid_val = str(eid.get("external-id-value", "")).strip()
                eid_url = ((eid.get("external-id-url") or {}).get("value") or "").strip()
                if eid_type == "doi" and eid_val:
                    doi_val = extract_doi_from_text(eid_val) or eid_val
                    break
                if not ext_url and eid_url:
                    ext_url = eid_url

        if not doi_val and ext_url:
            doi_val = extract_doi_from_text(ext_url)
        if doi_val and not ext_url:
            ext_url = f"https://doi.org/{doi_val}"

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
            "doi": doi_val,
            "link": ext_url,
            "entryType": entry_type,
            "raw_work_type": wtype,
            "abstract": abstract,
        }

    def _build_incoming_values(
        self,
        ctx: ScraperContext,
        meta: dict,
        lang: str,
        orcid: str,
        ref_id: str,
    ) -> dict:
        author_fallback = str(ctx.person.get("name") or ctx.config.get("author") or "").strip()
        authors = list(meta.get("authors") or ([author_fallback] if author_fallback else []))
        localized_type = ctx.publication_type_label(
            lang,
            meta.get("raw_work_type", ""),
            aliases=WORK_TYPE_ALIASES,
        )
        year_raw = str(meta.get("year", "")).strip()
        year_val: int | str = int(year_raw) if year_raw.isdigit() else year_raw

        link_val = str(meta.get("link", "")).strip()
        doi_val = str(meta.get("doi", "")).strip() or extract_doi_from_text(link_val)

        return {
            "ref": ref_id,
            "lang": lang,
            "layout": "publication/single",
            "scraped_by": self.name,
            "scraped_orcid": orcid,
            "title": meta.get("title", ""),
            "publication_type": localized_type,
            "type_label": localized_type,
            "entryType": meta.get("entryType", "article"),
            "author": ", ".join(authors),
            "authors": authors,
            "journal": meta.get("journal", ""),
            "publisher": meta.get("publisher", ""),
            "volume": meta.get("volume", ""),
            "issue": meta.get("issue", ""),
            "pages": meta.get("pages", ""),
            "year": year_val,
            "date": meta.get("date", ""),
            "doi": doi_val,
            "link": link_val,
        }

    def _format_new_markdown(
        self,
        ctx: ScraperContext,
        meta: dict,
        lang: str,
        orcid: str,
        ref_id: str,
    ) -> str:
        schema = ctx.get_schema("publication")
        incoming = self._build_incoming_values(ctx, meta, lang, orcid, ref_id)
        fm_block = schema.render_front_matter(incoming)

        abstract_heading = ctx.ui_label(lang, "abstract")
        keywords_heading = ctx.ui_label(lang, "keywords")
        abstract_text = str(meta.get("abstract") or "").strip()

        if abstract_text:
            body = f"\n\n### {abstract_heading}\n\n{abstract_text}\n\n#### {keywords_heading}\n"
        else:
            body = f"\n\n### {abstract_heading}\n\n\n#### {keywords_heading}\n"

        return fm_block + body

    def sync(self, ctx: ScraperContext, source_key: str, dry_run: bool = False) -> int:
        orcid = source_key
        lang_dirs = ctx.get_collection_lang_dirs(self.collection_dir_name, create=not dry_run)
        manual_dois, manual_links, manual_slugs, scraped_by_lang = self._index_publications(
            ctx, orcid, lang_dirs
        )

        try:
            orcid_data = fetch_json(ORCID_WORKS_URL.format(orcid=orcid))
        except Exception as exc:
            print(f"[ERROR] Failed to query ORCID API for {orcid}: {exc}", file=sys.stderr)
            return 0

        groups = (orcid_data or {}).get("group", []) if orcid_data else []
        print(f"[ORCID] Retrieved {len(groups)} work group(s) across languages: {', '.join(lang_dirs.keys())}")

        active_scraped_refs: set[str] = set()
        active_keep_paths: set[Path] = set()
        claimed_by_lang: dict[str, set[Path]] = {lang: set() for lang in lang_dirs}
        seen_keys: set[str] = set()
        written_files = 0

        for group in groups:
            summaries = group.get("work-summary") or []
            if not summaries:
                continue
            summary = summaries[0]
            put_code = summary.get("put-code")
            orcid_work_type = str(summary.get("type") or "").strip().lower()

            doi_raw, summary_url = self._extract_summary_doi_and_url(summaries)
            norm_d = normalize_doi(doi_raw)
            dedup_key = f"doi:{norm_d}" if norm_d else f"put:{put_code}"
            if dedup_key in seen_keys:
                continue
            seen_keys.add(dedup_key)

            if norm_d and norm_d in manual_dois:
                print(f"  [SKIP] DOI '{norm_d}' already exists as a manual publication.")
                continue

            meta = None
            if norm_d:
                try:
                    encoded_doi = urllib.parse.quote(norm_d, safe="")
                    cr_data = fetch_json(CROSSREF_API_URL.format(doi=encoded_doi))
                    if cr_data and "message" in cr_data:
                        meta = self._parse_crossref(doi_raw, cr_data, orcid_work_type=orcid_work_type)
                except Exception as exc:
                    print(f"  [WARN] Crossref lookup failed for {doi_raw} ({exc}); falling back to ORCID.")

            if not meta:
                meta = self._parse_orcid_work(
                    orcid,
                    summary,
                    put_code,
                    fallback_doi=doi_raw,
                    fallback_url=summary_url,
                )

            # Re-check manual deduplication after full detail/DOI-from-link extraction
            final_norm_doi = normalize_doi(meta.get("doi"))
            final_norm_link = normalize_url(meta.get("link"))
            title_slug = slugify(meta["title"]) or slugify(final_norm_doi) or f"orcid-{put_code}"

            if (
                (final_norm_doi and final_norm_doi in manual_dois)
                or (final_norm_link and final_norm_link in manual_links)
                or (title_slug in manual_slugs)
            ):
                print(f"  [SKIP] '{meta['title']}' already exists as a manual publication.")
                continue

            default_ref_id = f"{meta['year']}-{title_slug}"

            # Pre-match across languages so a custom shortened `ref` in one language can stay consistent
            matched_per_lang: dict[str, ExistingPublicationRecord | None] = {}
            shared_custom_ref = ""
            for lang in lang_dirs:
                rec = self._match_existing_record(
                    scraped_by_lang.get(lang, []),
                    claimed_by_lang[lang],
                    orcid,
                    meta,
                    default_ref_id,
                )
                matched_per_lang[lang] = rec
                if rec:
                    claimed_by_lang[lang].add(rec.path.resolve())
                    active_keep_paths.add(rec.path.resolve())
                    if rec.ref:
                        active_scraped_refs.add(rec.ref)
                        if not shared_custom_ref:
                            shared_custom_ref = rec.ref

            effective_new_ref = shared_custom_ref or default_ref_id
            active_scraped_refs.add(effective_new_ref)

            for lang, ldir in lang_dirs.items():
                matched_rec = matched_per_lang.get(lang)
                if matched_rec is not None:
                    target_path = matched_rec.path
                    incoming = self._build_incoming_values(
                        ctx,
                        meta,
                        lang,
                        orcid,
                        matched_rec.ref or effective_new_ref,
                    )
                    md_text, changed = SchemaTemplate.merge_existing_document(
                        matched_rec.raw_fm,
                        matched_rec.closing_delim,
                        matched_rec.raw_body,
                        matched_rec.fm,
                        incoming,
                    )
                    if not changed:
                        continue
                else:
                    target_path = ldir / f"{effective_new_ref}.md"
                    active_keep_paths.add(target_path.resolve())
                    md_text = self._format_new_markdown(ctx, meta, lang, orcid, effective_new_ref)
                    if target_path.is_file() and target_path.read_text(encoding="utf-8") == md_text:
                        continue

                if dry_run:
                    print(f"  [DRY-RUN] Would write -> {target_path.relative_to(ctx.repo_root)}")
                else:
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    target_path.write_text(md_text, encoding="utf-8")
                    print(f"  [SYNCED] -> {target_path.relative_to(ctx.repo_root)}")
                written_files += 1

        pruned = self.cleanup(
            ctx,
            dry_run=dry_run,
            keep_refs=active_scraped_refs,
            keep_paths=active_keep_paths,
        )
        print(f"[ORCID] Sync complete: {written_files} file(s) updated, {pruned} stale file(s) pruned.")
        return written_files
