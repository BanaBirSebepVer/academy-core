# Academy Core (`academy-theme`)

**Academy Core** is a Jekyll 4.3+ gem-based theme (`academy-theme`) for academic websites, course syllabi, and research portfolios.

It separates the **theme engine** (this repository) from **personal academic content** (stored in [`BanaBirSebepVer/Academy`](https://github.com/BanaBirSebepVer/Academy)).

---

## What It Includes

- **Automatic Setup:** Downstream sites inherit all collections, page routes, and front-matter defaults from the gem.
- **One Profile File (`_data/person.yml`):** Name, title, institution, photo, favicon, social links, and multilingual bios live in one place.
- **Built-in Languages (`tr` & `en`):** Turkish and English labels load automatically. Users can override single phrases in `_data/locales/<lang>.yml` or add new languages.
- **Custom 4-Color Palette:** Sites can set `primary`, `secondary`, `tertiary`, and `quaternary` colors in `_config.yml`.
- **Automatic WebP Images:** Converts `.jpg` and `.png` images to `.webp` during build, with automatic `.jpg`/`.png` fallback.
- **SEO & AI Readability:** Generates JSON-LD structured data, Google Scholar tags, `/robots.txt`, `/llms.txt`, `/llms-full.txt`, and `/ai.json`.
- **Bundled CLI Tools:** Includes `academy-sync`, `academy-verify`, and `academy-bundle-js`.

---

## Quick Start for a Site Repository

### 1. `Gemfile`

```ruby
source "https://rubygems.org"

gem "jekyll", "~> 4.3"

group :jekyll_plugins do
  gem "academy-theme", git: "https://github.com/BanaBirSebepVer/academy-core.git", branch: "main"
end
```

### 2. `_config.yml`

```yaml
url: "https://yourdomain.edu"
baseurl: ""
theme: academy-theme

default_lang: "tr"
languages: ["tr", "en"]

# Optional 4-color palette
colors:
  primary: "#03cc85"
  secondary: "#03bb7a"
  tertiary: "#2b2b36"
  quaternary: "#3182ce"
```

### 3. `_data/person.yml`

```yaml
name: "Jane Doe"
username: "janedoe"
email: "jane.doe@university.edu"
country: "TR"
avatar: "/assets/images/default-avatar.svg"
favicon: "/assets/images/favicon.ico"

socials:
  orcid: "0000-0002-1825-0097" # Leave "" to remove synced ORCID publications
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
    bio: "Kısa Türkçe akademik özgeçmiş."
  en:
    prefix: "Assoc. Prof. Dr."
    title: "Associate Professor"
    institution: "Sample University"
    faculty: "Faculty of Communication"
    department: "Department of New Media"
    fields: "Digital Communication"
    keywords: ["Data Science", "Network Analysis"]
    bio: "Short English academic biography."
```

---

## How to Customize

- **Change text labels:** Add only the keys you want to change in `_data/locales/tr.yml` or `_data/locales/en.yml`.
- **Override templates:** Add matching files in `_layouts/` or `_includes/`.
- **Override styles:** Add matching partials in `_sass/`.
- **Override assets or endpoints:** Add files in `assets/` or place `robots.txt`, `llms.txt`, `llms-full.txt`, or `ai.json` at the site root.

---

## Documentation

- [TUTORIAL.md](TUTORIAL.md) — Step-by-step guide for academicians in English (zero coding required)
- [TUTORIAL.tr.md](TUTORIAL.tr.md) — Akademisyenler için adım adım Türkçe kurulum ve yönetim rehberi
- [ARCHITECTURE.md](ARCHITECTURE.md) — How the gem, hooks, and folders work together
- [CONTRIBUTING.md](CONTRIBUTING.md) — How to contribute code, fixes, or translations
- [SUPPORT.md](SUPPORT.md) — Common fixes and where to ask for help
- [SECURITY.md](SECURITY.md) — How to report security issues privately
- [CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md) — Community behavior standards

---

## License

MIT License — see [LICENSE](LICENSE).
