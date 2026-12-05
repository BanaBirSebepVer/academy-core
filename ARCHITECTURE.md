# System Architecture

This document explains how **Academy** is structured so anyone can understand how the pieces fit together.

---

## 1. Two-Repository Design

Academy is split into two clean repositories:

1. **[`BanaBirSebepVer/academy-core`](https://github.com/BanaBirSebepVer/academy-core)** (`academy-theme` gem):
   - Holds the layouts, includes, Sass styles, JavaScript bundle, SVG icon sprite, built-in `tr`/`en` dictionaries, SEO/GEO endpoints, WebP optimizer, and CLI tools.
2. **[`BanaBirSebepVer/Academy`](https://github.com/BanaBirSebepVer/Academy)** (Client Starter):
   - Holds only the academician's own data (`_data/person.yml`, `_config.yml`), pages (`pages/`), and content (`_lessons/`, `_publications/`, `_project/`, `_posts/`, and CV folders).

---

## 2. How They Work Together

```mermaid
flowchart LR
    User["Academy (Forked Site)<br/>_config.yml, _data/person.yml, content"] --> Jekyll["Jekyll 4.3+ Build"]
    Core["academy-core (academy-theme gem)<br/>Layouts, Sass, JS, Locales, WebP, SEO"] --> Jekyll
    Jekyll --> Site["_site/ (Static HTML + WebP + JSON-LD + llms.txt)"]
```

---

## 3. Core Layers Inside `academy-core`

| Folder / File | What It Does |
| :--- | :--- |
| `_config.yml` | Default collections (`lessons`, `publications`, `project`, CV collections), permalinks, default colors, and WebP settings. |
| `lib/academy_theme.rb` | Jekyll hooks that inherit theme config, synthesize multi-language scopes, deep-merge `_data/locales/<lang>.yml`, and serve `/robots.txt`, `/llms.txt`, `/llms-full.txt`, and `/ai.json`. |
| `lib/academy_theme/version.rb` | Reads the active engine version from `academy-core` GitHub releases/tags or local Git tags. |
| `lib/academy_theme/webp_plugin.rb` | Converts `.jpg`/`.png` images to `.webp` during build and adds automatic `.jpg`/`.png` `onerror` fallbacks. |
| `lib/academy_theme/locales/` | Built-in `tr.yml` and `en.yml` UI and CV dictionaries. |
| `_layouts/` & `_includes/` | Page templates, modular lesson renderer, `resolve-person.html`, `theme-colors.html`, SVG icon sprite, and SEO/Schema.org tags. |
| `_sass/` & `assets/` | Modular SCSS stylesheets, vanilla ES6 JS modules bundled into `assets/js/bundle.js`, and fallback images. |
| `exe/` & `scripts/` | CLI executables (`academy-sync`, `academy-verify`, `academy-bundle-js`) and modular ORCID/Crossref scrapers (`scripts/scrapers/`). |

---

## 4. Key Design Rules

- **Single Source of Truth:** Personal info is read from `_data/person.yml` via `_includes/resolve-person.html` for every configured language in `languages:`.
- **Configurable 4-Color Palette:** `_includes/theme-colors.html` reads `colors.primary`, `secondary`, `tertiary`, and `quaternary` from `_config.yml` and falls back to defaults when omitted.
- **Full Override Support:** Any site using `academy-theme` can override any layout, include, Sass partial, locale key, asset, or GEO endpoint by placing a matching file in its own repository.
- **Public Analytics & Directory (`public_html/`):** Optional open analytics (`academy.banabirsebepver.com`) collects cookie-free pageviews and powers the Academic Network directory.
