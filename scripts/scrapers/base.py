#!/usr/bin/env python3
"""
Base Pluggable Scraper Architecture for Academy Theme
Location: scripts/scrapers/base.py
-----------------------------------------------------------------------------
Provides a language-agnostic, extensible base class (`BaseScraper`) and shared
`ScraperContext` so scrapers (ORCID publications, university course lists,
project registries, etc.) run cleanly in any downstream site consuming
`academy-theme`.
"""

from abc import ABC, abstractmethod
from pathlib import Path
import os
import re
import sys
import yaml


GEM_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_SITE_ROOT = Path(os.environ.get("ACADEMY_SITE_ROOT") or Path.cwd()).resolve()


def deep_merge(base: dict, override: dict) -> dict:
    result = dict(base)
    for k, v in override.items():
        if isinstance(result.get(k), dict) and isinstance(v, dict):
            result[k] = deep_merge(result[k], v)
        else:
            result[k] = v
    return result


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
    """Holds target site paths, merged `_config.yml`, `_data/person.yml`, and active locales."""

    def __init__(self, repo_root: Path | None = None):
        self.repo_root = (repo_root or DEFAULT_SITE_ROOT).resolve()
        theme_config = load_yaml_file(GEM_ROOT / "_config.yml")
        site_config = load_yaml_file(self.repo_root / "_config.yml")
        self.config = deep_merge(theme_config, site_config)
        self.person = load_yaml_file(self.repo_root / "_data" / "person.yml")
        self.default_lang = str(self.config.get("default_lang") or "tr").strip()
        self.languages = self._discover_languages()
        self.locales = {}
        for lang in self.languages:
            theme_loc = load_yaml_file(GEM_ROOT / "lib" / "academy_theme" / "locales" / f"{lang}.yml")
            user_loc = load_yaml_file(self.repo_root / "_data" / "locales" / f"{lang}.yml")
            self.locales[lang] = deep_merge(theme_loc, user_loc)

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
