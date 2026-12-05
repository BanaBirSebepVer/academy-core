# Contributing Guide

Thank you for helping improve **Academy** (`BanaBirSebepVer/Academy`) and **academy-theme** (`BanaBirSebepVer/academy-core`)!

---

## 1. Where Should Changes Go?

- **Theme layouts, styles, JavaScript, Ruby hooks, locales, and scripts:** Submit a Pull Request to **`BanaBirSebepVer/academy-core`**.
- **Starter template pages, workflows, and sample content:** Submit a Pull Request to **`BanaBirSebepVer/Academy`**.

> **First time setting up your own site?** Read [TUTORIAL.md](TUTORIAL.md) first—you do not need to open a Pull Request just to publish your personal site.

---

## 2. Community Standards

- Follow our [Code of Conduct](.github/CODE_OF_CONDUCT.md) and treat everyone with respect.
- Cite sources properly and never upload copyrighted books or paywalled PDFs.

---

## 3. Local Development Setup

You need **Git**, **Ruby (`>= 3.0`)**, **Bundler**, and **Python (`>= 3.10`)**.

```bash
# 1. Clone both repositories side by side
git clone https://github.com/BanaBirSebepVer/academy-core.git
git clone https://github.com/BanaBirSebepVer/Academy.git

# 2. Install dependencies and start local preview
cd Academy
bundle install
./serve.sh
```

Open **`http://localhost:4000`** in your browser. Edits in `academy-core` appear automatically when you run `./serve.sh` from `Academy`.

---

## 4. Content & Schema Rules

All Markdown files use YAML front matter (`---`) at the top:

- **Publications (`_publications/<lang>/*.md`):** Require `title`, `date` (`YYYY-MM-DD`), and `lang`.
- **Courses (`_lessons/<lang>/<course-slug>/`):**
  - Main course file requires `title`, `layout: lesson/single`, and `modules: [...]`.
  - Weekly files (`week-*.md`) require `layout: lesson/week`, `order` (number), `label`, and `topic`.
- **Posts (`_posts/<lang>/YYYY-MM-DD-slug.md`):** Require `title`, `date`, and `lang`.
- **Languages:** Keep UI text in `lib/academy_theme/locales/tr.yml` and `en.yml` (never hardcode UI strings inside HTML or JS).

---

## 5. Checks Before Opening a Pull Request

1. If you edited files in `assets/js/modules/`, rebuild `assets/js/bundle.js`:
   ```bash
   python3 scripts/bundle_js.py
   ```
2. Build the gem package to verify `academy-theme.gemspec`:
   ```bash
   gem build academy-theme.gemspec
   ```
3. Validate the starter site and run a local build:
   ```bash
   cd ../Academy
   bundle exec academy-verify --skip-network
   ./serve.sh --build
   ```

Keep Pull Requests focused on one fix or feature, and include a short description of what changed and how you tested it.
