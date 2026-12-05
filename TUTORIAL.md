# Tutorial: Build Your Academic Website Step by Step

This guide is written for professors, lecturers, researchers, and students. **You do not need programming experience** to run or update your site.

---

## 1. Launch Your Site in 5 Minutes

1. Sign in to [GitHub](https://github.com).
2. Open the starter repository: [BanaBirSebepVer/Academy](https://github.com/BanaBirSebepVer/Academy).
3. Click **Fork** in the top-right corner to create your own copy.
4. Open **Settings → Pages** in your forked repository.
5. Under **Build and deployment → Source**, choose **GitHub Actions** (or **Deploy from a branch → `gh-pages`**).

Your site will build automatically and go live at `https://yourusername.github.io/Academy/` (or `https://yourusername.github.io/` if you name the repository `yourusername.github.io`).

---

## 2. Edit Files Directly in Your Browser

You do not need to install anything on your computer to update your site:

- **Quick edit:** Open any file on GitHub, click the **Pencil icon**, make your changes, and click **Commit changes**.
- **Full browser editor:** Open your repository on GitHub and press the **`.`** (period) key to open VS Code in your browser.

GitHub rebuilds your site automatically about 1 minute after you save.

---

## 3. Set Up Your Profile (`_data/person.yml`)

Open `_data/person.yml` in your repository. Everything about you is stored in this single file:

- `name`, `email`, `country`, `avatar`, `favicon`
- `socials`: your `orcid`, `google_scholar`, `github`, `linkedin`, and other links
- `profiles.tr` and `profiles.en`: your academic title, university, faculty, department, keywords, and biography in each language

### Automatic ORCID Publications
- Add your 16-digit ORCID ID under `socials.orcid` (for example, `orcid: "0000-0002-1825-0097"`).
- GitHub Actions will fetch your public ORCID works into `_publications/` for every configured language.
- If you later clear `orcid: ""`, synced ORCID files are removed automatically while your manually added publications stay safe.

---

## 4. Set Your Colors & Languages (`_config.yml`)

Open `_config.yml` to adjust site-wide settings:

```yaml
url: "https://yourusername.github.io"
baseurl: "/Academy"
theme: academy-theme

default_lang: "tr"
languages: ["tr", "en"]

colors:
  primary: "#03cc85"
  secondary: "#03bb7a"
  tertiary: "#2b2b36"
  quaternary: "#3182ce"
```

- Remove or leave out any color under `colors:` to use the default theme colors.
- Add extra language codes to `languages:` (for example `["tr", "en", "de"]`) and add matching `_data/locales/<lang>.yml` and `pages/<lang>/` folders when you want more languages.

---

## 5. Add Your Content

- **CV Sections:** Add Markdown files in `_educations/`, `_academic_positions/`, `_awards/`, `_conferences/`, `_experiences/`, `_memberships/`, and `_certificates/` under `tr/` and `en/`.
- **Courses (`_lessons/`):** Each course has its own folder (e.g., `_lessons/en/my-course/`) with a main file (`layout: lesson/single`) and sub-files like `description.md`, `grading.md`, and `week-01.md`.
- **Publications (`_publications/`):** Add `.md` files with `title`, `date`, `lang`, and optional `doi`, `journal`, `authors`, and `abstract`.
- **Articles (`_posts/`):** Name files `YYYY-MM-DD-title.md` inside `_posts/tr/` or `_posts/en/`.
- **Images:** Upload `.jpg` or `.png` images to `assets/images/`. During build, the theme converts them to `.webp` automatically and falls back to `.jpg`/`.png` if needed.

---

## 6. Print Your CV or Course Syllabus

Open your homepage or any course page and press **`Cmd + P`** (macOS) or **`Ctrl + P`** (Windows/Linux). The print layout automatically hides menus and buttons and formats a clean, black-and-white CV or syllabus.

---

## 7. Preview Locally (Optional)

If you prefer editing on your own computer:

```bash
git clone https://github.com/yourusername/Academy.git
cd Academy
bundle install
./serve.sh
```

Then open `http://localhost:4000` in your browser.
