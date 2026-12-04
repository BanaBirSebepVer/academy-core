#!/usr/bin/env python3
"""
Base Pluggable Scraper Architecture for Academy Engine
Location: scripts/scrapers/base.py
-----------------------------------------------------------------------------
Provides a language-agnostic, extensible base class (`BaseScraper`) and shared
`ScraperContext` so new scrapers (ORCID publications, university course lists,
project registries, etc.) can be added as independent modules.

Key guarantees:
  1. Reads centralized academician configuration from `_data/person.yml`.
  2. Dynamically resolves ALL configured languages (`site.languages` in
     `_config.yml` + any existing language subdirectories) — never hardcodes
     only `tr` or `en`.
  3. Tags generated Markdown files with `scraped_by: "<module_name>"` so
     when a user removes an identifier (e.g. `orcid: ""`), all scraped files
     for that module are cleanly removed across every language folder without
     touching manually authored files.
"""

from abc import ABC, abstractmethod
from pathlib import Path
import re
import sys
import yaml


REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def load_yaml_file(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception as exc:
        print(f"[WARN] Could not parse YAML file {path}: {exc}", file=sys.stderr)
        return {}


def parse_front_matter(md_path: Path) -> dict:
    try:
        text = md_path.read_text(encoding="utf-8")
    except Exception:
        return {}
    if not text.startswith("---"):
        return {}
    match = re.search(r"^(?:---|\.\.\.)\s*$", text[3:], re.MULTILINE)
    if not match:
        return {}
    try:
        data = yaml.safe_load(text[3 : 3 + match.start()])
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


class ScraperContext:
    """Holds repository paths, `_config.yml`, `_data/person.yml`, and active languages."""

    def __init__(self, repo_root: Path = REPO_ROOT):
        self.repo_root = repo_root
        self.config = load_yaml_file(repo_root / "_config.yml")
        self.person = load_yaml_file(repo_root / "_data" / "person.yml")
        self.default_lang = str(self.config.get("default_lang") or "tr").strip()
        self.languages = self._discover_languages()
        self.locales = {
            lang: load_yaml_file(repo_root / "_data" / "locales" / f"{lang}.yml")
            for lang in self.languages
        }

    def _discover_languages(self) -> list[str]:
        langs = []
        cfg_langs = self.config.get("languages")
        if isinstance(cfg_langs, list):
            for code in cfg_langs:
                c = str(code).strip()
                if c and c not in langs:
                    langs.append(c)
        if self.default_lang and self.default_lang not in langs:
            langs.insert(0, self.default_lang)

        # Also include any language locale file present in _data/locales/
        locales_dir = self.repo_root / "_data" / "locales"
        if locales_dir.is_dir():
            for yml in sorted(locales_dir.glob("*.yml")):
                c = yml.stem.strip()
                if c and c not in langs:
                    langs.append(c)

        return langs or ["tr", "en"]

    def get_collection_lang_dirs(self, collection_dir_name: str, create: bool = False) -> dict[str, Path]:
        """Returns {lang_code: Path} for all configured + existing language subdirectories."""
        col_root = self.repo_root / collection_dir_name
        dirs: dict[str, Path] = {}
        for lang in self.languages:
            p = col_root / lang
            if create:
                p.mkdir(parents=True, exist_ok=True)
            dirs[lang] = p

        if col_root.is_dir():
            for sub in sorted(col_root.iterdir()):
                if sub.is_dir() and not sub.name.startswith(".") and sub.name not in dirs:
                    dirs[sub.name] = sub
        return dirs

    def ui_label(self, lang: str, key: str, fallback: str) -> str:
        loc = self.locales.get(lang) or {}
        ui = loc.get("ui") if isinstance(loc.get("ui"), dict) else {}
        val = ui.get(key)
        return str(val).strip() if val else fallback


class BaseScraper(ABC):
    """Abstract base class for pluggable data scrapers."""

    name: str = "base"
    collection_dir_name: str = ""

    @abstractmethod
    def get_source_key(self, ctx: ScraperContext) -> str | None:
        """
        Return the active identifier/URL enabling this scraper (e.g. ORCID ID).
        Return None or '' when unconfigured/removed so scraped data is cleaned up.
        """

    @abstractmethod
    def sync(self, ctx: ScraperContext, source_key: str, dry_run: bool = False) -> int:
        """Fetch remote items and write multilingual Markdown files. Return count written/updated."""

    def cleanup(
        self,
        ctx: ScraperContext,
        dry_run: bool = False,
        keep_refs: set[str] | None = None,
    ) -> int:
        """
        Removes Markdown files previously generated by this scraper (`scraped_by == self.name`)
        across ALL language folders when `ref` is not in `keep_refs` (or all if `keep_refs` is None).
        Never touches manually created files.
        """
        if not self.collection_dir_name:
            return 0

        removed = 0
        lang_dirs = ctx.get_collection_lang_dirs(self.collection_dir_name, create=False)
        for _lang, ldir in lang_dirs.items():
            if not ldir.is_dir():
                continue
            for md_file in sorted(ldir.rglob("*.md")):
                fm = parse_front_matter(md_file)
                if str(fm.get("scraped_by", "")).strip() != self.name:
                    continue
                file_ref = str(fm.get("ref", "")).strip()
                if keep_refs is not None and file_ref in keep_refs:
                    continue

                rel = md_file.relative_to(ctx.repo_root)
                if dry_run:
                    print(f"  [DRY-RUN] Would remove scraped file -> {rel}")
                else:
                    md_file.unlink()
                    print(f"  [REMOVED] -> {rel}")
                removed += 1
        return removed

    def run(self, ctx: ScraperContext, dry_run: bool = False) -> None:
        source_key = self.get_source_key(ctx)
        if not source_key:
            print(f"[{self.name.upper()}] Identifier is empty/unset in _data/person.yml. Cleaning up any previously scraped '{self.name}' items...")
            removed = self.cleanup(ctx, dry_run=dry_run, keep_refs=None)
            print(f"[{self.name.upper()}] Cleanup complete ({removed} file(s) removed).")
            return

        print(f"[{self.name.upper()}] Active source configured: {source_key}")
        self.sync(ctx, source_key, dry_run=dry_run)
