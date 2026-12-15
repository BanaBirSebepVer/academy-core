#!/usr/bin/env python3
"""
Base Pluggable Scraper Architecture for Academy Theme
Location: scripts/scrapers/base.py
-----------------------------------------------------------------------------
Provides a language-agnostic, extensible base class (`BaseScraper`),
schema template loader (`SchemaTemplate`), and shared `ScraperContext` so
scrapers (ORCID publications, university course lists, project registries,
etc.) run cleanly in any downstream site consuming `academy-theme`.
"""

from abc import ABC, abstractmethod
import json
from pathlib import Path
import os
import re
import sys
import yaml


GEM_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_SITE_ROOT = Path(os.environ.get("ACADEMY_SITE_ROOT") or Path.cwd()).resolve()

_FRONT_MATTER_RE = re.compile(
    r"^---[ \t]*\r?\n(.*?\r?\n)?((?:---|\.\.\.)[ \t]*(?:\r?\n|$))",
    re.DOTALL,
)
_TOP_LEVEL_KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:")


def deep_merge(base: dict, override: dict) -> dict:
    result = dict(base)
    for k, v in override.items():
        if isinstance(result.get(k), dict) and isinstance(v, dict):
            result[k] = deep_merge(result[k], v)
        else:
            result[k] = v
    return result


def is_empty_value(val) -> bool:
    if val is None:
        return True
    if isinstance(val, str):
        return val.strip() == ""
    if isinstance(val, (list, dict, tuple, set)):
        return len(val) == 0
    return False


def load_yaml_file(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception as exc:
        print(f"[WARN] Could not parse YAML file {path}: {exc}", file=sys.stderr)
        return {}


def parse_markdown_document(md_path: Path) -> tuple[dict, str, str, str]:
    """
    Splits a Markdown file into `(front_matter_dict, raw_fm_text, closing_delim, raw_body)`.
    Preserves `raw_fm_text` and `raw_body` verbatim for non-destructive updates.
    """
    try:
        text = md_path.read_text(encoding="utf-8")
    except Exception:
        return {}, "", "", ""

    match = _FRONT_MATTER_RE.match(text)
    if not match:
        return {}, "", "", text

    raw_fm = match.group(1) or ""
    closing_delim = match.group(2)
    raw_body = text[match.end() :]
    try:
        parsed = yaml.safe_load(raw_fm)
        fm_dict = parsed if isinstance(parsed, dict) else {}
    except Exception:
        fm_dict = {}

    return fm_dict, raw_fm, closing_delim, raw_body


def parse_front_matter(md_path: Path) -> dict:
    return parse_markdown_document(md_path)[0]


def format_yaml_entry(key: str, value) -> list[str]:
    """Formats a single top-level YAML key-value pair cleanly."""
    if isinstance(value, list):
        if not value:
            return [f"{key}: []"]
        lines = [f"{key}:"]
        for item in value:
            lines.append(f"  - {json.dumps(str(item), ensure_ascii=False)}")
        return lines

    if isinstance(value, bool):
        return [f"{key}: {'true' if value else 'false'}"]

    if isinstance(value, int):
        return [f"{key}: {value}"]

    if key == "year" and isinstance(value, str) and value.strip().isdigit():
        return [f"{key}: {int(value.strip())}"]

    str_val = "" if value is None else str(value)
    return [f"{key}: {json.dumps(str_val, ensure_ascii=False)}"]


class SchemaTemplate:
    """
    Loads a grouped YAML metadata schema (e.g. `lib/academy_theme/schemas/publication.yml`),
    preserving key order, empty/default values, and section comments.
    """

    def __init__(self, schema_path: Path, override_path: Path | None = None):
        self.schema_path = schema_path
        self.defaults: dict = {}
        self.section_comments: dict[str, list[str]] = {}
        self._load_file(schema_path)
        if override_path and override_path.is_file():
            self._load_file(override_path)

    def _load_file(self, path: Path) -> None:
        if not path.is_file():
            return
        raw_text = path.read_text(encoding="utf-8")
        parsed = load_yaml_file(path)
        for k, v in parsed.items():
            self.defaults[k] = [] if isinstance(v, list) and not v else v

        seen_any_key = False
        pending_comments: list[str] = []
        for raw_line in raw_text.splitlines():
            stripped = raw_line.strip()
            if not stripped:
                if not seen_any_key:
                    pending_comments = []
                continue

            if stripped.startswith("#"):
                # Skip decorative banner separator lines (`# ====...`)
                if re.match(r"^#\s*[=-]{4,}\s*$", stripped):
                    continue
                pending_comments.append(stripped)
                continue

            key_match = _TOP_LEVEL_KEY_RE.match(raw_line)
            if key_match:
                seen_any_key = True
                key_name = key_match.group(1)
                if pending_comments:
                    self.section_comments[key_name] = list(pending_comments)
                    pending_comments = []

    def render_front_matter(self, values: dict) -> str:
        """Renders complete grouped YAML front-matter (`--- ... ---`) for a newly created file."""
        lines = ["---"]
        emitted_any = False

        for key, default_val in self.defaults.items():
            comments = self.section_comments.get(key)
            if comments:
                if emitted_any:
                    lines.append("")
                lines.extend(comments)

            if key in values and values[key] is not None:
                val = values[key]
            else:
                val = list(default_val) if isinstance(default_val, list) else default_val

            lines.extend(format_yaml_entry(key, val))
            emitted_any = True

        lines.append("---")
        return "\n".join(lines)

    @staticmethod
    def merge_existing_document(
        raw_fm: str,
        closing_delim: str,
        raw_body: str,
        existing_fm: dict,
        incoming_values: dict,
    ) -> tuple[str, bool]:
        """
        Non-destructively updates an existing Markdown file:
        - Never overwrites any non-empty value already set in `existing_fm`.
        - Never re-inserts keys that are absent/deleted from `existing_fm`.
        - Fills in keys present in `existing_fm` ONLY when their current value is empty
          and `incoming_values` provides a non-empty value.
        - Preserves `raw_body` below `---` verbatim.
        Returns `(updated_full_text, changed_bool)`.
        """
        updates: dict = {}
        for key, current_val in existing_fm.items():
            if not is_empty_value(current_val):
                continue
            incoming_val = incoming_values.get(key)
            if not is_empty_value(incoming_val):
                updates[key] = incoming_val

        if not updates:
            return f"---\n{raw_fm}{closing_delim}{raw_body}", False

        patched_fm = raw_fm
        for key, new_val in updates.items():
            formatted_lines = format_yaml_entry(key, new_val)
            single_line_pattern = re.compile(
                rf"^({re.escape(key)}\s*:)[ \t]*(?:\"\"|''|\[\]|null|~)?([ \t]*(?:#.*)?)$",
                re.MULTILINE,
            )
            if single_line_pattern.search(patched_fm):
                def _repl(m, _lines=formatted_lines):
                    comment_suffix = m.group(2) or ""
                    if len(_lines) == 1:
                        return f"{_lines[0]}{comment_suffix}"
                    return f"{_lines[0]}{comment_suffix}\n" + "\n".join(_lines[1:])

                patched_fm = single_line_pattern.sub(_repl, patched_fm, count=1)
            else:
                # Multi-line empty construct fallback (e.g. `key:\n` followed by blank/next key)
                block_pattern = re.compile(
                    rf"^{re.escape(key)}\s*:[ \t]*\r?\n(?:[ \t]+(?:#.*)?\r?\n)*",
                    re.MULTILINE,
                )
                if block_pattern.search(patched_fm):
                    replacement = "\n".join(formatted_lines) + "\n"
                    patched_fm = block_pattern.sub(lambda _m, r=replacement: r, patched_fm, count=1)

        # Verify patched YAML parses cleanly; if not, keep original front-matter safe
        try:
            verified = yaml.safe_load(patched_fm)
            if not isinstance(verified, dict):
                return f"---\n{raw_fm}{closing_delim}{raw_body}", False
        except Exception:
            return f"---\n{raw_fm}{closing_delim}{raw_body}", False

        changed = patched_fm != raw_fm
        return f"---\n{patched_fm}{closing_delim}{raw_body}", changed


class ScraperContext:
    """Holds target site paths, merged `_config.yml`, `_data/person.yml`, schemas, and active locales."""

    def __init__(self, repo_root: Path | None = None):
        self.repo_root = (repo_root or DEFAULT_SITE_ROOT).resolve()
        theme_config = load_yaml_file(GEM_ROOT / "_config.yml")
        site_config = load_yaml_file(self.repo_root / "_config.yml")
        self.config = deep_merge(theme_config, site_config)
        self.person = load_yaml_file(self.repo_root / "_data" / "person.yml")
        self.default_lang = str(self.config.get("default_lang") or "tr").strip()
        self.languages = self._discover_languages()
        self.locales: dict[str, dict] = {}
        self._schemas: dict[str, SchemaTemplate] = {}
        for lang in self.languages:
            self.locales[lang] = self._load_merged_locale(lang)

    def _load_merged_locale(self, lang: str) -> dict:
        """
        Loads locale dictionary with downstream override priority:
        1. Downstream site override `_data/locales/<lang>.yml`
        2. Built-in theme locale `lib/academy_theme/locales/<lang>.yml`
        """
        theme_loc = load_yaml_file(GEM_ROOT / "lib" / "academy_theme" / "locales" / f"{lang}.yml")
        user_loc = load_yaml_file(self.repo_root / "_data" / "locales" / f"{lang}.yml")
        return deep_merge(theme_loc, user_loc)

    def get_locale(self, lang: str) -> dict:
        code = str(lang or "").strip()
        if not code:
            return {}
        if code not in self.locales:
            self.locales[code] = self._load_merged_locale(code)
        return self.locales[code]

    def get_schema(self, name: str) -> SchemaTemplate:
        if name not in self._schemas:
            theme_schema = GEM_ROOT / "lib" / "academy_theme" / "schemas" / f"{name}.yml"
            site_schema = self.repo_root / "_data" / "schemas" / f"{name}.yml"
            self._schemas[name] = SchemaTemplate(theme_schema, site_schema)
        return self._schemas[name]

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

    def ui_label(self, lang: str, key: str, fallback: str | None = None) -> str:
        loc = self.get_locale(lang)
        ui = loc.get("ui") if isinstance(loc.get("ui"), dict) else {}
        val = ui.get(key)
        if val and str(val).strip():
            return str(val).strip()
        if fallback is not None:
            return fallback
        return " ".join(part.capitalize() for part in str(key).replace("-", "_").split("_") if part)

    def publication_type_label(
        self,
        lang: str,
        raw_type: str,
        aliases: dict[str, str] | None = None,
    ) -> str:
        """
        Resolves localized `publication_type` / `type_label` dynamically:
        1. Downstream `_data/locales/<lang>.yml` -> `publication_types`
        2. Theme `lib/academy_theme/locales/<lang>.yml` -> `publication_types`
        3. Fallback to ORCID's raw type slug formatted cleanly (zero hardcoded labels).
        """
        norm_key = str(raw_type or "").strip().lower().replace("_", "-")
        loc = self.get_locale(lang)
        pub_types = loc.get("publication_types") if isinstance(loc.get("publication_types"), dict) else {}

        candidates = []
        if norm_key:
            candidates.append(norm_key)
            if aliases and norm_key in aliases and aliases[norm_key] not in candidates:
                candidates.append(aliases[norm_key])

        for candidate in candidates:
            val = pub_types.get(candidate)
            if val and str(val).strip():
                return str(val).strip()

        if not norm_key:
            return ""
        return " ".join(part.capitalize() for part in norm_key.split("-") if part)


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
        keep_paths: set[Path] | None = None,
    ) -> int:
        """
        Removes Markdown files previously generated by this scraper (`scraped_by == self.name`)
        across ALL language folders when neither their resolved path is in `keep_paths` nor
        their `ref` is in `keep_refs` (or removes all when both `keep_refs` and `keep_paths` are None).
        Never touches manually created files.
        """
        if not self.collection_dir_name:
            return 0

        removed = 0
        resolved_keep_paths = {p.resolve() for p in keep_paths} if keep_paths is not None else None
        lang_dirs = ctx.get_collection_lang_dirs(self.collection_dir_name, create=False)
        for _lang, ldir in lang_dirs.items():
            if not ldir.is_dir():
                continue
            for md_file in sorted(ldir.rglob("*.md")):
                fm = parse_front_matter(md_file)
                if str(fm.get("scraped_by", "")).strip() != self.name:
                    continue

                if resolved_keep_paths is not None and md_file.resolve() in resolved_keep_paths:
                    continue

                file_ref = str(fm.get("ref", "")).strip()
                if keep_refs is not None and file_ref and file_ref in keep_refs:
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
            removed = self.cleanup(ctx, dry_run=dry_run, keep_refs=None, keep_paths=None)
            print(f"[{self.name.upper()}] Cleanup complete ({removed} file(s) removed).")
            return

        print(f"[{self.name.upper()}] Active source configured: {source_key}")
        self.sync(ctx, source_key, dry_run=dry_run)
