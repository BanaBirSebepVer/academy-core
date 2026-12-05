# Academy Theme (`academy-theme`)

A modular, multilingual, SEO & GEO-optimized **Jekyll 4.3+ Gem-Based Theme** for academicians, researchers, and university laboratories.

---

## Features

- **Zero-Config Theme Inheritance (Jekyll 4.3+):** Automatically inherits collections (`lessons`, `publications`, `project`, `educations`, `awards`, `academic_positions`, `conferences`, `experiences`, `memberships`, `certificates`, `person`), permalink structures, front-matter defaults, and dynamic multi-language scopes.
- **Single Source of Truth (`_data/person.yml`):** Centralizes academician identity, prefix, titles, affiliations, social/ORCID profiles, avatar, favicon, and localized biographies across any number of configured languages.
- **Deep-Merged Localization (`tr` & `en` built-in):** Bundled Turkish and English UI/CV dictionaries (`lib/academy_theme/locales/`) with recursive deep-merge support for partial `_data/locales/<lang>.yml` overrides or brand-new languages.
- **Built-in SEO, Schema.org & GEO Endpoints:** Automatically serves `/robots.txt`, `/llms.txt`, `/llms-full.txt`, and `/ai.json` alongside JSON-LD structured data and Google Scholar `citation_*` tags.
- **Bundled CLI Utilities:** Run `bundle exec academy-sync` (modular ORCID/Crossref scraper), `bundle exec academy-verify` (front-matter & network linter), and `bundle exec academy-bundle-js` without copying script files.

---

## Quick Start (Downstream Site / `BanaBirSebepVer/Academy`)

### 1. `Gemfile`

```ruby
# frozen_string_literal: true

source "https://rubygems.org"

gem "jekyll", "~> 4.3"

group :jekyll_plugins do
  gem "academy-theme", git: "https://github.com/BanaBirSebepVer/academy-core.git", branch: "main"
end
```

### 2. Minimal `_config.yml`

```yaml
url: "https://yourdomain.edu"
baseurl: ""
theme: academy-theme

default_lang: "tr"
languages: ["tr", "en"]
```

### 3. Central Academician Profile (`_data/person.yml`)

```yaml
name: "Jane Doe"
username: "janedoe"
email: "jane.doe@university.edu"
country: "TR"
avatar: "/assets/images/default-avatar.svg"
favicon: "/assets/images/favicon.ico"

socials:
  orcid: "0000-0002-1825-0097" # Set "" to remove scraped ORCID publications
  google_scholar: "https://scholar.google.com/citations?user=YOUR_ID"
  github: "https://github.com/janedoe"

profiles:
  tr:
    prefix: "Doç. Dr."
    title: "Öğretim Üyesi"
    institution: "Örnek Üniversitesi"
    faculty: "İletişim Fakültesi"
    department: "Yeni Medya Bölümü"
    fields: "Dijital İletişim"
    keywords: ["Veri Bilimi", "Ağ Analizi"]
    bio: "Türkçe akademik özgeçmiş metni."
  en:
    prefix: "Assoc. Prof. Dr."
    title: "Associate Professor"
    institution: "Sample University"
    faculty: "Faculty of Communication"
    department: "Department of New Media"
    fields: "Digital Communication"
    keywords: ["Data Science", "Network Analysis"]
    bio: "English academic biography."
```

---

## Customization & Overrides

Standard Jekyll gem-theme resolution applies across every layer:

- **Locale Partial Overrides:** Create `_data/locales/tr.yml` or `_data/locales/en.yml` containing *only* the keys you want to change (e.g., `ui: { home: "Ana Sayfa" }`); `academy-theme` deep-merges your keys onto its built-in dictionaries. Add `_data/locales/de.yml` and `"de"` in `languages:` to introduce a new language.
- **Layouts & Includes:** Place matching files in `_layouts/` or `_includes/` to override the theme's templates.
- **Sass Partials & Colors:** Place matching partials in `_sass/` (e.g., `_sass/_color.scss`) to customize design tokens or component styles.
- **Static Assets & GEO Endpoints:** Place matching files in `assets/` (or `robots.txt`, `llms.txt`, `llms-full.txt`, `ai.json` at root) to override built-in assets or endpoints.

---

## CLI Tools

```bash
# Synchronize ORCID publications across all configured languages (or clean up if orcid: "")
bundle exec academy-sync

# Validate Markdown front-matter & course module integrity
bundle exec academy-verify --skip-network

# Rebuild assets/js/bundle.js (with optional local module overrides in assets/js/modules/)
bundle exec academy-bundle-js
```

---

## License

Released under the [MIT License](LICENSE).
