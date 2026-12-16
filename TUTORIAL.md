# Complete Academic Website Guide (Zero-Coding Required)

> **Türkçe Kılavuz:** Bu rehberin Türkçe sürümü için [TUTORIAL.tr.md](TUTORIAL.tr.md) dosyasına geçebilirsiniz.

Welcome! This step-by-step handbook is written specifically for university professors, lecturers, postdoctoral fellows, and doctoral researchers. **You do not need any programming, terminal, or software installation knowledge to build and maintain your website.** Every step in this guide is performed **100% inside your regular web browser** on GitHub.

---

## Table of Contents

1. [Introduction: Why This System & What You Will Build (5-Minute Overview)](#1-introduction-why-this-system--what-you-will-build-5-minute-overview)
2. [Step 1: Copy the Template & Enable GitHub Pages (Getting Your Live Web Address)](#2-step-1-copy-the-template--enable-github-pages-getting-your-live-web-address)
3. [Step 2: Enable GitHub Actions Permissions (CRITICAL — Mandatory for ORCID Sync & Publishing)](#3-step-2-enable-github-actions-permissions-critical--mandatory-for-orcid-sync--publishing)
4. [Step 3: Set Up Your Academic Identity (`_data/person.yml`)](#4-step-3-set-up-your-academic-identity-_datapersonyml)
5. [Step 4: Upload Your Profile Photo & CV (`assets/images/`)](#5-step-4-upload-your-profile-photo--cv-assetsimages)
6. [Step 5: Managing & Enriching ORCID Publications (`_publications/`)](#6-step-5-managing--enriching-orcid-publications-_publications)
7. [Step 6: Creating Detailed Courses, Weekly Syllabi & Grading Breakdowns (`_lessons/`)](#7-step-6-creating-detailed-courses-weekly-syllabi--grading-breakdowns-_lessons)
8. [Step 7: Adding New Custom Pages & Automatic Site Integration (`pages/`)](#8-step-7-adding-new-custom-pages--automatic-site-integration-pages)
9. [Step 8: Adding Projects, CV History Entries & Blog Posts](#9-step-8-adding-projects-cv-history-entries--blog-posts)
10. [Step 9: Site Settings, Colors, Languages & Troubleshooting FAQ](#10-step-9-site-settings-colors-languages--troubleshooting-faq)
11. [Optional Appendix: Previewing on Your Own Computer (Advanced / Optional)](#optional-appendix-previewing-on-your-own-computer-advanced--optional)

---

## 1. Introduction: Why This System & What You Will Build (5-Minute Overview)

### Why Scholars Use This Architecture Instead of Commercial Website Builders
Many academics either rely on rigid university profile pages that rarely get updated, or pay recurring annual fees for commercial website builders and hosting servers—only to lose their entire archive years later when a subscription expires or a platform shuts down.

**Academy** solves this permanently through a clean separation between **your scholarly archive** and **the publishing engine**:

- **Your Content Lives in Plain Text:** Your biography, publications, course syllabi, and projects are stored as simple, human-readable text files (Markdown `.md` and YAML `.yml`) in your own GitHub repository. Even thirty years from now, plain text files can be opened on any computer without proprietary software.
- **Zero Hosting or Domain Fees:** GitHub Pages hosts public academic websites free of charge, over secure HTTPS, with no advertisements and no bandwidth fees.
- **An Automated Publishing Assistant (GitHub Actions):** Whenever you edit a text file in your browser and click **Commit changes** ("Save"), GitHub's background publishing assistant (**GitHub Actions**) automatically fetches the [`academy-theme`](https://github.com/BanaBirSebepVer/academy-core) design engine, typesets your pages, optimizes your images into fast `.webp` files, generates APA/IEEE/Oxford/BibTeX citations, and publishes the updated website within roughly **60 to 90 seconds**.

### What Your Website Includes Out of the Box
- **Multilingual Support (TR / EN & Beyond):** Seamless language switching between Turkish, English, or additional languages, linking translated counterparts of every page, course, and publication.
- **Automated ORCID Publication Synchronization:** Pulls your public works from ORCID and Crossref, groups them on your homepage by localized publication type (*Article*, *Book*, *Book Chapter*, *Conference Paper*, *Thesis*, etc.), and sorts them from newest to oldest year.
- **Modular University Course Syllabi:** Dedicated course portals featuring learning outcomes, policies, expandable week-by-week schedules, and assessment cards that automatically verify your grading weights add up to **100%**.
- **Instant Print-Ready CV & Course Syllabus:** Pressing `Ctrl + P` (Windows) or `Cmd + P` (Mac) on your homepage prints a clean, black-and-white academic curriculum vitae; pressing print on any course page formats an official university syllabus.
- **Google Scholar, SEO & AI Readability:** Automatically embeds Google Scholar meta tags, Schema.org JSON-LD structured data, sitemaps, and machine-readable research indexes (`/llms.txt`, `/llms-full.txt`, `/ai.json`) so search engines and AI research assistants cite your work accurately.

### 3 Items to Prepare Before You Begin
1. **A Free GitHub Account:** Sign up at [github.com](https://github.com). Registering with (or adding) your institutional `.edu` / `.edu.tr` email address is recommended so you also qualify for GitHub Education faculty benefits.
2. **Your 16-Digit ORCID iD:** For example, `0000-0002-1825-0097` from [orcid.org](https://orcid.org) (make sure your works on ORCID are set to **Everyone / Public** visibility).
3. **A Folder on Your Desktop:** Place a clear **profile photo** (e.g., `firstname-lastname.jpg`) and, optionally, your **CV PDF** file (e.g., `firstname-lastname-cv.pdf`) in one folder so they are ready to upload.

---

## 2. Step 1: Copy the Template & Enable GitHub Pages (Getting Your Live Web Address)

### 1.1 Copy the Starter Repository into Your Account
1. Log in to [GitHub](https://github.com) in your web browser.
2. Open the starter repository: **[https://github.com/BanaBirSebepVer/Academy](https://github.com/BanaBirSebepVer/Academy)**.
3. In the upper-right corner of the page, click **Use this template → Create a new repository** *(if that button is not shown, click **Fork** instead—both create an independent copy under your own account)*.
4. **Choose Your Repository Name Carefully:**
   - **Recommended — `<your-github-username>.github.io`:** If your GitHub username is `ayseyilmaz`, naming your repository **`ayseyilmaz.github.io`** gives you a clean, root-level personal academic address:
     `https://ayseyilmaz.github.io`
   - **Alternative — `Academy` (or another name):** If you already have a `.github.io` site and name this repository `Academy`, GitHub publishes your site inside a subfolder address:
     `https://ayseyilmaz.github.io/Academy/`
   > **Why does this name matter?** GitHub reserves the special repository name `<username>.github.io` as your primary personal domain on GitHub Pages. Naming it `<username>.github.io` avoids having `/Academy/` in every link you share on business cards and email signatures.
5. Make sure visibility is set to **Public** (required for free GitHub Pages hosting), and click **Create repository** (or **Create fork**).

### 1.2 Activate GitHub Pages Publishing
Now tell GitHub that its automated publishing assistant should serve your website publicly:

1. Inside your newly created repository, click the **Settings** tab in the top navigation bar (gear icon).
2. In the left sidebar under *Code and automation*, click **Pages**.
3. Under **Build and deployment**, find the **Source** dropdown menu.
4. Change **Source** to **GitHub Actions** *(no Save button is needed—GitHub saves this selection immediately)*.

### 1.3 How to Check Your Live Deployment Status
- Click the **Actions** tab in the top navigation bar of your repository.
- Whenever a build is running (`Deploy Academic Site to GitHub Pages`), you will see a spinning **amber/yellow circle** next to it.
- Once finished (about 60–90 seconds), it turns into a **green checkmark (✓)**, and your live web address appears under **Settings → Pages** at the top of the screen ("*Your site is live at ...*").

---

## 3. Step 2: Enable GitHub Actions Permissions (CRITICAL — Mandatory for ORCID Sync & Publishing)

> **⚠️ DO NOT SKIP THIS STEP:**
> When you copy or fork any repository on GitHub, GitHub automatically restricts background workflows to **read-only** mode as a security precaution. Why? Because GitHub wants your explicit consent before allowing an automated script—even a trusted one—to write newly imported ORCID publication files into your repository. Until you grant **Read and write permissions**, the ORCID importer cannot save your publications.

Follow these three quick sub-steps once:

### 2.1 Grant Workflow Read & Write Permissions
1. In your repository, click **Settings** in the top menu bar.
2. In the left sidebar, click **Actions** to expand it, then click **General**.
3. Scroll near the bottom of the page to the **Workflow permissions** section.
4. Select **Read and write permissions** (*"Workflows have read and write permissions in the repository for all scopes"*).
5. Click the **Save** button directly underneath that section.

### 2.2 Enable Workflows & Run Your First Check
1. Click the **Actions** tab in the top menu bar of your repository.
2. *If you forked the repository*, GitHub may display a yellow/green notice saying *"Workflows aren't being run on this forked repository"*. Click the green button **"I understand my workflows, go ahead and enable them"**.
3. In the left sidebar of the **Actions** page, you will see two automated assistants:
   - **Deploy Academic Site to GitHub Pages** — Builds and publishes your live website whenever you save a file.
   - **Sync ORCID Publications** — Imports your public works from ORCID into `_publications/` (you will run this right after adding your ORCID number in Step 3!).

---

## 4. Step 3: Set Up Your Academic Identity (`_data/person.yml`)

### Why Everything About You Lives in One File ("Single Source of Truth")
In traditional websites, your academic title ("Associate Professor") and university name are typed separately on the homepage, the CV header, the contact page, the sidebar, and Google Scholar metadata tags. When you receive a promotion, you end up hunting through ten pages to update your title.

In **Academy**, **`_data/person.yml`** is your **Single Source of Truth**. Change your academic prefix, institution, photo, or social link once in `_data/person.yml`, and every page, citation block, print-CV header, and SEO tag across every language updates automatically.

### How to Edit `_data/person.yml` in Your Browser
1. Click the **Code** tab at the top-left of your GitHub repository.
2. Click the **`_data`** folder, then click **`person.yml`**.
3. In the upper-right corner of the file preview box, click the **Pencil icon (✏️ Edit this file)**.
4. Replace the sample information with your own details using the field guide below.
5. When finished, click the green **Commit changes...** button in the top-right corner, and click **Commit changes** again in the confirmation pop-up.

### Three Golden Rules of YAML Formatting (Think of It Like an Index Card)
A `.yml` (YAML) file is simply a structured catalog card made of `key: "value"` pairs. Because a computer reads the spacing strictly, keep these three simple habits:
1. **Keep Text Inside Straight Double Quotes (`" "`):** Always leave the opening and closing `"` around your text—for example, `title: "Associate Professor"`. If your biography contains a double quote inside it, use single quotes or typographic quotes (`“ ”`) inside the outer `"..."`.
2. **Respect Leading Spaces (Indentation):** Notice how `orcid:` is indented by **2 spaces** under `socials:`, and `prefix:` is indented by **4 spaces** under `profiles:` → `tr:`. Never use the `Tab` key; simply keep each line aligned vertically with the line above it.
3. **Never Delete the Colon and Space (`: `):** Always leave a space right after the colon (`name: "Ayşe Yılmaz"`, not `name:"Ayşe Yılmaz"`).

### Complete Field Reference for `_data/person.yml`

```yaml
name: "Ayşe Yılmaz"
username: "ayseyilmaz"
email: "ayse.yilmaz@university.edu.tr"
country: "TR"
avatar: "/assets/images/ayse-yilmaz.jpg"
favicon: "/assets/images/favicon.ico"

socials:
  orcid: "0000-0002-1825-0097"
  google_scholar: "https://scholar.google.com/citations?user=YOUR_ID"
  github: "https://github.com/ayseyilmaz"
  linkedin: "https://linkedin.com/in/ayseyilmaz"
  x: ""
  email: "ayse.yilmaz@university.edu.tr"
  website: "https://ayseyilmaz.github.io"

profiles:
  tr:
    prefix: "Doç. Dr."
    title: "Öğretim Üyesi"
    institution: "Örnek Üniversitesi"
    faculty: "İletişim Fakültesi"
    department: "Yeni Medya ve İletişim Bölümü"
    fields: "Medya Sosyolojisi, Dijital Kültür ve Veri Gazeteciliği"
    keywords: ["Medya Sosyolojisi", "Veri Gazeteciliği", "Ağ Analizi"]
    bio: "Medya sosyolojisi ve dijital iletişim alanında çalışan öğretim üyesiyim..."
    languages:
      - name: "Türkçe (Anadil)"
      - name: "İngilizce (İleri Düzey)"

  en:
    prefix: "Assoc. Prof. Dr."
    title: "Associate Professor"
    institution: "Sample University"
    faculty: "Faculty of Communication"
    department: "Department of New Media and Communication"
    fields: "Media Sociology, Digital Culture, and Data Journalism"
    keywords: ["Media Sociology", "Data Journalism", "Network Analysis"]
    bio: "I am an Associate Professor working at the intersection of media sociology and digital communication..."
    languages:
      - name: "Turkish (Native)"
      - name: "English (Fluent)"
```

| Key | Purpose |
| :--- | :--- |
| `name` | Your full name without academic titles (titles go under `prefix` so each language uses its proper academic abbreviation). |
| `username` | Short identifier (lowercase letters, no spaces). |
| `email` | Institutional email displayed on your CV header and schema metadata. |
| `country` | Two-letter country code (e.g., `"TR"`, `"US"`, `"GB"`, `"DE"`). |
| `avatar` | Path to your profile photo inside `assets/images/` (always begins with `/assets/images/...`). |
| `favicon` | Small browser-tab icon (keep `"/assets/images/favicon.ico"` unless uploading your own). |
| `socials.orcid` | Your 16-digit ORCID iD. Saving this triggers the ORCID importer; setting `""` clears imported ORCID files. |
| `socials.*` | Full `https://...` URLs to your Google Scholar, GitHub, LinkedIn, ResearchGate (`researchgate`), Academia.edu (`academia`), Scopus (`scopus`), Web of Science (`web_of_science`), YouTube (`youtube`), Bluesky (`bluesky`), or X (`x`) accounts. Leave unused ones as `""`—empty icons are automatically hidden! |
| `profiles.<lang>.prefix` | Localized academic prefix (`"Dr. Öğr. Üyesi"`, `"Doç. Dr."`, `"Prof. Dr."` in TR; `"Asst. Prof. Dr."`, `"Assoc. Prof. Dr."`, `"Prof. Dr."` in EN). |
| `profiles.<lang>.title` | Institutional position title (`"Öğretim Üyesi"` / `"Associate Professor"`). |
| `profiles.<lang>.institution` / `faculty` / `department` | Your university, faculty, and department in each language. |
| `profiles.<lang>.fields` & `keywords` | Summary of your research areas and keyword tags. |
| `profiles.<lang>.bio` | Homepage biography paragraph in each language. |
| `profiles.<lang>.languages` | Spoken/research languages listed at the bottom of your homepage CV. |

> **Trigger Your Initial ORCID Import Now:**
> Once you save your 16-digit ORCID number in `_data/person.yml`, GitHub automatically starts the **Sync ORCID Publications** workflow! You can also trigger it manually anytime: open the **Actions** tab → click **Sync ORCID Publications** on the left → click **Run workflow** on the right → click the green **Run workflow** button.

---

## 5. Step 4: Upload Your Profile Photo & CV (`assets/images/`)

### 4.1 Prepare Clean File Names First
Before uploading any photo or PDF from your desktop, rename it using **only lowercase English letters, numbers, and hyphens (`-`)**—no spaces and no Turkish/special characters:
- Good: `ayse-yilmaz.jpg`, `ayse-yilmaz-cv.pdf`
- Avoid: `Ayşe Yılmaz Fotoğraf (Son).JPG`

> **⚠️ Why Case-Sensitivity Matters on Web Servers:**
> Windows and macOS treat `.JPG` and `.jpg` as the same file, **but Linux web servers (including GitHub Pages) treat `ayse-yilmaz.JPG` and `ayse-yilmaz.jpg` as two completely different files!** Always make sure the uppercase/lowercase spelling in `_data/person.yml` matches your uploaded file name character-for-character.

### 4.2 Upload Your Profile Photo & CV PDF via Browser
1. In your GitHub repository, click **`assets`**, then click **`images`**.
2. In the upper-right area, click **Add file → Upload files**.
3. Drag and drop your profile photo (e.g., `ayse-yilmaz.jpg`)—and optionally your CV PDF (`ayse-yilmaz-cv.pdf`)—into the browser box.
4. Click the green **Commit changes** button at the bottom.
5. Open **`_data/person.yml`**, click the pencil icon (✏️), and verify `avatar` matches your exact file name:
   ```yaml
   avatar: "/assets/images/ayse-yilmaz.jpg"
   ```
   *(Even though you upload a `.jpg` or `.png` file, you always write `.jpg` or `.png` in `_data/person.yml` and your posts. Behind the scenes during build, `academy-theme` automatically converts your photos into ultra-fast `.webp` images and updates every HTML tag for you, while keeping favicon files untouched!)*
6. If you uploaded `ayse-yilmaz-cv.pdf` into `assets/images/`, its public download link anywhere on your site will be `/assets/images/ayse-yilmaz-cv.pdf` *(tip: visitors and you can also generate an always-up-to-date PDF CV directly from your live homepage by pressing `Ctrl + P` / `Cmd + P` → **Save as PDF**)*.

---

## 6. Step 5: Managing & Enriching ORCID Publications (`_publications/`)

### 5.1 What ORCID Provides vs. What Scholars Enrich Manually
Transparency about bibliographic databases is essential:
- **What ORCID & Crossref Provide Automatically:** Title (`title`), publication type (`publication_type` / `entryType`), authors (`author` / `authors`), journal name (`journal`), publisher (`publisher`), volume (`volume`), issue (`issue`), page range (`pages`), publication year and date (`year`, `date`), DOI (`doi`—including extracting DOIs embedded inside external URLs), and online link (`link`).
- **What ORCID Usually Does Not Store:** University thesis details (`degree`, `advisor`, `faculty`, `department`), book editors (`editors`), book edition (`edition`), publisher city (`publisher_place`), conference city and dates (`conference_location`, `conference_date`), full abstracts, keywords (`keywords`), downloadable full-text PDF paths (`pdf`), and publication cover thumbnails (`image`).

To save you from ever memorizing field names, whenever `academy-sync` creates a new publication file in **`_publications/tr/`** and **`_publications/en/`**, it generates the **complete APA 7th grouped metadata card** (`publication.yml` schema) with empty `""` or `[]` placeholders ready for you to fill in!

### 5.2 How to Enrich an Imported Publication in Your Browser
1. Click **`_publications`** → **`tr`** (for Turkish) or **`en`** (for English).
2. Click the `.md` file of the publication you wish to enrich, then click the **Pencil icon (✏️)**.
3. You will see all 7 grouped sections at the top between the two `---` lines (the "library index card"), followed by the Markdown body (`### Özet` / `### Abstract`) below the second `---`:

```yaml
---
# Core Metadata
ref: "2019-civil-disobedience-in-spain"
lang: "tr"
layout: "publication/single"
scraped_by: "orcid"
scraped_orcid: "0000-0002-1825-0097"
title: "Civil Disobedience in Spain: Comparison of BBC’s and TRT’s Representation of Catalan Autonomy"
publication_type: "Kitap Bölümü"
type_label: "Kitap Bölümü"
type_url: ""
entryType: "incollection"

# Authors & Contributors
author: "Can Bekcan"
authors:
  - "Can Bekcan"
editors: "M. Ersoy & N. Türksoy"

# Source Details (Journal, Book, Conference, Thesis)
journal: ""
volume: ""
issue: ""
article_number: ""
issn: ""
book_title: "5th International Conference in Communication and Media Studies"
edition: "1. Baskı"
isbn: "978-9963-00-000-0"
conference_name: "5th International Conference in Communication and Media Studies"
conference_location: "Gazimağusa"
conference_date: "Eylül 2019"
degree: ""
institution: "Doğu Akdeniz Üniversitesi"
faculty: "İletişim Fakültesi"
department: "Yeni Medya ve Gazetecilik Bölümü"
advisor: ""

# Publication & Pagination
year: 2019
date: "2019-09-15"
publisher: "EMU Press"
publisher_place: "Famagusta"
pages: "13-19"

# Identifiers & Online Access
doi: ""
link: "https://www.researchgate.net/publication/..."
pdf: "/assets/images/publications/chapter-2019.pdf"

# Keywords
keywords:
  - "Sivil İtaatsizlik"
  - "Medya Temsili"
  - "Barış Gazeteciliği"

# Visual & Sorting
image: "/assets/images/publications/crcp-2019.png"
image_srcset: ""
image_width: ""
image_height: ""
order: ""
---

### Özet

Write or paste your publication abstract here.

#### Anahtar Kelimeler
Sivil İtaatsizlik, Medya Temsili, Barış Gazeteciliği.
```

> **Note on `keywords`:** Adding keywords under `keywords:` does two things automatically: (1) makes your publication filterable by topic on your Publications archive page, and (2) automatically computes your **Top 5 Research Interest Hashtags** displayed in the hero banner of your homepage!

### 5.3 Built-In Safety Guarantees (Your Manual Edits Are Never Overwritten)
Researchers understandably ask: *"If I spend twenty minutes fixing typos, shortening a long filename, adding my thesis advisor, and writing an abstract, will the next automatic ORCID sync overwrite my work?"*

**No—the synchronization engine is strictly non-destructive by design:**
1. **Automatic Localized Grouping & Sorting:** Publication types are automatically translated using the theme's locale dictionaries (`Makale` / `Article`, `Kitap` / `Book`, `Kitap Bölümü` / `Book Chapter`, `Bildiri` / `Conference Paper`, `Tez` / `Thesis`, `Rapor` / `Report`, `Çalışma Tebliği` / `Working Paper`). On your homepage CV, publications are automatically grouped by type and arranged by **unique descending year** (newest to oldest).
2. **Non-Empty Edits Are Never Overwritten:** Any field containing text you entered (`title`, `publisher`, `date`, `advisor`, `type_label`, etc.) is never overwritten by future ORCID syncs. Only fields that are still empty (`""` or `[]`) can be filled if new metadata appears on ORCID.
3. **Shortened Filenames & `ref` Slugs Are Matched Smartly:** If ORCID generates a long filename and you rename it to `2019-civil-disobedience.md` (and shorten `ref`), `academy-sync` matches your existing file via `scraped_orcid` + DOI / URL / normalized title + year so **it will never create a duplicate file**.
4. **Deleted Unused Fields Stay Deleted:** If you delete blank lines you do not need (such as `isbn` or `advisor` on a journal article), future syncs will **never re-insert** those deleted lines.
5. **Your Abstract & Markdown Body Stay 100% Untouched:** Everything below the second `---` line is preserved character-for-character.

### 5.4 Adding a Manual Publication (Not Listed on ORCID) & Pairing TR/EN Versions
To add a national book chapter, thesis, or report that is not on ORCID:
1. Open **`_publications/tr`** (or **`_publications/en`**) and click **Add file → Create new file**.
2. Name the file `2024-medya-etiği.md` (use ASCII letters: `2024-medya-etigi.md`).
3. Copy the template above, **leave `scraped_by: ""` and `scraped_orcid: ""` empty** (or omit those two lines—that tells the system this is a 100% manual record that ORCID cleanup must never touch!), fill in the fields you want, and click **Commit changes**.
4. **Pairing Turkish and English Versions:** Give both `_publications/tr/2024-medya-etigi.md` and `_publications/en/2024-media-ethics.md` the **exact same `ref`** value (for example, `ref: "2024-media-ethics"`), with `lang: "tr"` in the Turkish file and `lang: "en"` in the English file. Clicking the `TR | EN` flag switcher on that publication page will jump directly between the two translations!

---

## 7. Step 6: Creating Detailed Courses, Weekly Syllabi & Grading Breakdowns (`_lessons/`)

In **Academy**, a course is not a single cramped text box—it is a **modular academic syllabus folder**. Each course gets its own folder inside `_lessons/tr/` (for Turkish courses) and/or `_lessons/en/` (for English courses), where the main course index card stitches together clean building blocks: course description, learning outcomes, policies, week-by-week schedule rows, and grading breakdowns.

> **Bonus CV Automation:** The `institution` and `appointments` fields you enter on your courses **automatically build and chronologically sort the "Academic Appointments" (*Akademik Atamalar*) section on your homepage CV!**

### 6.1 Step-by-Step: Create a New Course Folder & Main Syllabus File in Your Browser
Suppose you want to create a course called **Data Journalism (`NMEJ204`)** in English (and/or Turkish).

1. Open **`_lessons`** → **`en`** (for Turkish, open **`_lessons`** → **`tr`**).
2. Click **Add file → Create new file**.
3. In the *Name your file...* box at the top, type the **course folder name**, then a forward slash **`/`** (typing `/` in GitHub automatically creates a new folder!), followed by the main file name:
   `data-journalism/data-journalism.md`
   *(For the Turkish counterpart inside `_lessons/tr/`, type e.g. `veri-gazeteciligi/veri-gazeteciligi.md`.)*
4. Paste the verified main course metadata template below:

```yaml
---
ref: "data-journalism"
lang: "en"
layout: "lesson/single"
title: "Data Journalism"
course_code: "NMEJ204"
course_order: 2
term: "Fall 2026"
category: "Data and Digital Platforms"
institution: "Eastern Mediterranean University"
faculty: "Faculty of Communication and Media Studies"
department: "Department of New Media and Journalism"
institution_url: "https://fcms.emu.edu.tr"
institution_initial: "EMU"
instructor: "Assoc. Prof. Dr. Ayşe Yılmaz"
appointments:
  - instructor_title: "Associate Professor"
    course_date: "2024 - Present"
    instructor_title_duration: "2024 - Present"
duties:
  - "Designed hands-on data scraping, cleaning, and visualization laboratories for undergraduate journalism students."
description: "Data harvesting, spreadsheet cleaning, open-source verification, and visual storytelling for journalists."
active_nav: "lessons"
lecture_notes_url: ""
discord: ""
teams: ""
whatsapp: ""
telegram: ""
slack: ""
zoom: ""
email: "ayse.yilmaz@university.edu.tr"
modules:
  - description.md
  - outcomes.md
  - policy.md
  - grading.md
  - week-01.md
  - week-02.md
  - notes.md
---
```

5. Click **Commit changes**.

#### Key Course Metadata Fields Explained
- `ref`: Shared identifier connecting the Turkish and English versions of the same course (both `veri-gazeteciligi.md` and `data-journalism.md` use `ref: "data-journalism"`).
- `layout`: Must be `"lesson/single"` on the main course file so it appears in the Courses catalog and renders the full syllabus layout.
- `course_code`, `term`, `category`, `course_order`: Display the course badge, semester (`Fall 2026` / `2026 Güz`), subject area filter (and automatic "Related Courses" sidebar!), and display order. Any credits/ECTS or classroom/schedule details can be noted in `term` (e.g., `"Fall 2026 • 3 Credits (6 ECTS) • Lab B-12"`) or inside `description.md`.
- `discord`, `teams`, `whatsapp`, `telegram`, `slack`, `zoom`, `email`: Fill in any channel URL you use for the class; buttons appear automatically in the course header and sidebar, while blank `""` channels stay completely hidden.
- `modules`: The exact reading order in which your syllabus sections appear on the course page! Every filename listed under `modules:` sits inside this same course folder (`_lessons/en/data-journalism/`).

---

### 6.2 Adding Description, Learning Outcomes, Course Policies & Notes Modules
Inside your new course folder (`_lessons/en/data-journalism/`), click **Add file → Create new file** to create each module you listed under `modules:`:

#### A. Course Description & Completion Requirements (`description.md`)
```markdown
---
layout: lesson/description
title: "Course Description and Completion Requirements"
sitemap: false
---

This course introduces computational reporting, public dataset verification, and data visualization for newsrooms.

- **Credits / Workload:** 3 Local Credits / 6 ECTS (2 hours lecture + 2 hours computer lab per week)
- **Classroom & Schedule:** Tuesday 10:30–12:20 & Thursday 14:30–16:20, Media Lab 2

> ℹ️ **Software Note:** All tools used in this course are free and browser-based.
{: .lesson-info}

> ⚠️ **Mandatory Attendance:** Students must attend at least **70%** of classes and lab sessions to pass the course.
{: .lesson-warning}
```
*(Notice `{: .lesson-info}` and `{: .lesson-warning}` right below a `>` quote line—those style blue information boxes and amber warning boxes automatically!)*

#### B. Learning Outcomes (`outcomes.md`)
```markdown
---
layout: lesson/outcomes
title: "Learning Outcomes"
order: 1
sitemap: false
---

Upon successful completion of this course, students will be able to:

- Locate, verify, and request structured public-interest datasets.
- Clean messy tabular records and detect statistical anomalies responsibly.
- Design accessible charts and ethical data-driven news stories.
```

#### C. Course Policy (`policy.md`) & Useful Resources (`notes.md`)
Use `layout: lesson/policy` for `policy.md` (academic integrity, late submission rules) and `layout: lesson/notes` for `notes.md` (recommended readings, software links, datasets), always adding `sitemap: false` so helper modules are embedded cleanly into the main syllabus page rather than indexed separately by Google.

---

### 6.3 Weekly Course Plan (*Haftalık Ders İçeriği* — `week-01.md` to `week-14.md`)
Every file with `layout: lesson/week` listed in `modules:` is automatically merged into an **interactive Weekly Schedule Table** sorted by `order` (`1` through `14` or `16`).

Inside your course folder, click **Add file → Create new file**, name it **`week-01.md`**, and use these exact YAML keys:

```markdown
---
layout: lesson/week
order: 1
label: "Week 1"
topic: "Introduction to Data Journalism and Open Data Sources"
reading: "Gray & Bounegru, Data Journalism Handbook, Ch. 1–2"
sitemap: false
---

In our opening session, we examine landmark investigative data stories and distinguish empirical data reporting from opinion journalism.

- **In-Class Lab Activity:** Exploring national statistical portals and downloading CSV tables.
- **Deliverable / Preparation:** Bring two examples of data charts published in national news outlets.
```

- **`order`** *(number, required)*: `1`, `2`, `3`, ..., `14` — controls exact chronological row sorting.
- **`label`** *(text, required)*: `"Week 1"` (or `"1. Hafta"`, `"Week 7 (Midterm)"`).
- **`topic`** *(text, required)*: Main lecture subject shown in the central column.
- **`reading`**: Required reading, homework, or lab prompt shown in the third column *(also accepts `assignment` or `practice`; use `"—"` if none)*.
- **Markdown Body Below `---` (Expandable Details Drawer):** Any text, bullet points, or links you write below `---` automatically adds a clickable **`▾` dropdown arrow** to that week's row! Students can click any week to expand its detailed lab instructions, and when printing the syllabus (`Ctrl + P` / `Cmd + P`), all 14 weeks expand automatically on paper.

---

### 6.4 Grading & Assessment Breakdown (*Notlandırma ve Değerlendirme*)
The theme includes an intelligent **100% Grading Weight Validator**: it sums all `percentage` numbers across your course assessments and automatically warns you on the page if your weights total less than or more than **100%**.

You can define your grading breakdown in **either** of two ways (both are natively supported):

#### Option A (Simplest): One Single `grading.md` File Containing All Assessments
Create **`grading.md`** inside your course folder (and include `- grading.md` in `modules:`):

```markdown
---
layout: lesson/grading
title: "Exams & Grading Breakdown"
sitemap: false
items:
  - title: "Midterm Exam"
    percentage: 30
    description: "Written conceptual exam and in-lab dataset cleaning exercise (Week 7)."
  - title: "Weekly Homework & Lab Assignments"
    percentage: 20
    description: "Four applied data verification and visualization exercises (5% each)."
  - title: "Attendance & Active Participation"
    percentage: 10
    description: "Active engagement in weekly newsroom critique and lab workshops."
  - title: "Final Investigative Data Project"
    percentage: 40
    description: "Original data-driven news report with cleaned dataset, methodology note, and two charts."
---

All assignments must be submitted before the announced deadline with original data sources documented.
```

#### Option B (Detailed Rubrics): Separate Module Files per Assessment Item
If you want long, multi-paragraph evaluation rubrics for each exam or project (just like the sample `practicals.md` and `final-project.md` in `_lessons/`), create separate files in your course folder and list them consecutively in `modules:` (e.g., `- midterm.md`, `- assignments.md`, `- final-project.md`):

```markdown
---
layout: lesson/grading
title: "Final Investigative Data Project"
percentage: 40
order: 3
sitemap: false
---

Students produce an original 1,500-word data-driven news article supported by reproducible public datasets.

**Evaluation Criteria:**
- Dataset originality and source verification (10 pts)
- Data cleaning accuracy and methodological transparency (10 pts)
- Clarity and accessibility of visual charts (10 pts)
- News writing quality and journalistic ethics (10 pts)
```
When placed consecutively in `modules:`, the theme automatically groups all `lesson/grading` files under the *Exams & Grading* section and checks that their `percentage` values add up to `100`.

---

## 8. Step 7: Adding New Custom Pages & Automatic Site Integration (`pages/`)

### How the Navigation Menu Discovers Pages Automatically
You never need to edit HTML menus or header templates to add a new page to your website. The theme's navigation bar (`navigation.html`) automatically scans **`pages/tr/`** (when viewing the Turkish site) and **`pages/en/`** (when viewing the English site), reads each `.md` file's front-matter index card, and places it in the sidebar menu sorted by **`nav_order`**!

For reference, the starter pages use these `nav_order` positions:
`1` About/CV (`home`) • `2` Academic (`academic`, with *Courses* and *Publications* nested underneath) • `3` Projects (`projects`) • `4` Posts (`post`) • `5` Research (`research-hub`) • `6` Contact (`contact`).

You can add three kinds of custom pages directly in your browser:

### 7.1 Case A: Add a Brand-New Top-Level Menu Page (e.g., *Student Resources* or *Reading List*)
1. Open **`pages`** → **`en`**, and click **Add file → Create new file**.
2. Name the file **`reading-list.md`**.
3. Paste the following front-matter and Markdown content:

```markdown
---
ref: "reading-list"
lang: "en"
layout: "page"
title: "Recommended Reading List & Student Resources"
nav_title: "Reading List"
nav_order: 6
permalink: /en/reading-list/
active_nav: "reading-list"
---

# Recommended Reading List & Student Resources

Welcome! Below you will find foundational textbooks, style guides, and thesis writing resources for my students.

## Core Books
- **Media Sociology:** Shoemaker, P. J., & Reese, S. D. (2014). *Mediating the Message in the 21st Century*.
- **Research Methods:** Krippendorff, K. (2018). *Content Analysis: An Introduction to Its Methodology*.
```
4. Click **Commit changes**.
5. Now create its Turkish counterpart so bilingual visitors can switch languages seamlessly:
   - Open **`pages`** → **`tr`**, click **Add file → Create new file**, and name it **`okuma-listesi.md`**.
   - Use the **exact same `ref: "reading-list"`**, set `lang: "tr"`, `nav_title: "Okuma Listesi"`, `nav_order: 6`, and `permalink: /okuma-listesi/`.

### 7.2 Case B: Add a Page Inside a Dropdown Submenu (Under an Existing Menu Item)
Want your new page (e.g., *Thesis Supervision Guidelines*) to appear inside the **Academic** dropdown menu right underneath *Courses* and *Publications*?
Simply add **`parent: academic`** (matching the `ref` of `academic.md`!) to your page's front-matter:

```yaml
---
ref: "supervision"
lang: "en"
layout: "page"
title: "Graduate Thesis Supervision Guidelines"
nav_title: "Thesis Supervision"
parent: academic
nav_order: 3
permalink: /en/supervision/
active_nav: "supervision"
---
```

### 7.3 Case C: Hide a Standalone Page from the Menu (`nav_exclude: true`) or Build a Multi-Page Hub (`folder-page`)
- **Unlisted Direct-Link Page:** If you want a live page (such as `/en/event-flyer/`) that you can share via link or QR code **without** cluttering your main sidebar menu, add `nav_exclude: true` to its front-matter.
- **Searchable Multi-Card Hub (like `pages/en/research/`):** Look at `pages/en/research/index.md` (`layout: folder-page`) and `pages/en/research/01-sample-research-field.md`. Any folder inside `pages/<lang>/` whose `index.md` uses `layout: folder-page` automatically collects all sibling `.md` files in that same folder (`nav_exclude: true`, `order: 1`, `category`, `badge_label`, `excerpt`) into a searchable, filterable portfolio grid!

---

## 9. Step 8: Adding Projects, CV History Entries & Blog Posts

Every content collection in your repository has **`tr/`** and **`en/`** subfolders so your Turkish and English CVs stay cleanly separated. To add a new item in any collection below, open `<folder>/en/` (and `<folder>/tr/`), click **Add file → Create new file**, name it `02-short-name.md`, paste the matching template, and click **Commit changes**.

### 8.1 Research Projects & Initiatives (`_project/tr/` & `_project/en/`)
Appears both on the dedicated **Projects** page (with its own detail page!) and under **Projects** on your homepage CV:
```markdown
---
ref: "digital-literacy-grant"
lang: "en"
title: " Youth Digital Media Literacy Project"
subtitle: "Principal Investigator • TÜBİTAK 1001"
role: "Principal Investigator"
organization: "Sample University"
start_year: "2024"
end_year: "Present"
category: "research"
badge_label: "Funded Research"
badge_color: "#03cc85"
status: "Active (2024 – Present)"
link: "https://example.org"
link_text: "Project Portal"
tags: ["Media Literacy", "Youth Studies"]
order: 1
details:
  - "Led a 4-person research team conducting nationwide surveys across 12 universities."
---

Detailed project summary, methodology, and outputs written in standard Markdown.
```

### 8.2 Homepage CV History Collections (Quick Copy-Paste Templates)

#### A. Education (`_educations/tr/` & `_educations/en/`)
```yaml
---
degree: "Ph.D."
year: "2020"
field: "Communication and Media Studies"
institution: "Eastern Mediterranean University"
order: 1
---
```

#### B. Honors, Grants & Fellowships (`_awards/tr/` & `_awards/en/`)
```yaml
---
title: "Postdoctoral Research Fellowship | University of Oxford"
start_year: "2021"
end_year: "2022"
order: 1
details:
  - "Awarded full visiting research fellowship for comparative digital journalism studies."
---
```

#### C. Conference Presentations (`_conferences/tr/` & `_conferences/en/`)
*(Automatically grouped by descending year on your homepage CV!)*
```yaml
---
title: "Algorithmic Gatekeeping in Public Service Media"
conference: "IAMCR Annual Conference"
conference_url: "https://iamcr.org"
year: "2025"
author: "Ayşe Yılmaz"
order: 1
---
```

#### D. Academic & University Administrative Services (`_academic_positions/tr/` & `_academic_positions/en/`)
```yaml
---
title: "Vice Chair of Department | Sample University"
role: "Vice Chair"
institution: "Sample University - Faculty of Communication"
link: "https://university.edu.tr"
start_year: "2023"
end_year: "Present"
order: 1
details:
  - "Coordinated curriculum accreditation, Erasmus+ exchange agreements, and semester course scheduling."
---
```

#### E. Professional & Industry Experience (`_experiences/tr/` & `_experiences/en/`)
```yaml
---
title: "Digital News Editor | Public Broadcasting Desk"
role: "Digital News Editor"
company: "National News Agency"
link: ""
start_year: "2016"
end_year: "2019"
order: 1
details:
  - "Managed real-time verification workflows and multimedia newsroom publishing."
---
```

#### F. Professional Memberships & Editorial Boards (`_memberships/tr/` & `_memberships/en/`)
```yaml
---
title: "European Communication Research and Education Association (ECREA)"
role: "Executive Member"
organization: "ECREA"
link: "https://ecrea.eu"
start_year: "2022"
end_year: "Present"
order: 1
---
```

#### G. Additional Skills & Certificates (`_certificates/tr/` & `_certificates/en/`)
```yaml
---
title: "Computational Social Science Summer Institute Certificate"
certificate: "SICSS Fellow"
issuer: "Summer Institute in Computational Social Science"
link: ""
issuer_link: "https://compsocialscience.github.io/summer-institute/"
start_year: "2023"
end_year: "2023"
order: 1
---
```

### 8.3 Academic Blog Posts & Essays (`_posts/tr/` & `_posts/en/`)
> **Important File Naming Rule for Posts:** Jekyll requires post file names to start with the publication date in **`YYYY-MM-DD-title-slug.md`** format—for example: `_posts/en/2026-10-15-ethics-of-ai-in-education.md`.

```markdown
---
ref: "ethics-of-ai-in-education"
lang: "en"
layout: "post/single"
title: "The Ethics of Generative AI in University Seminars"
date: 2026-10-15
categories: ["Higher Education"]
tags: ["AI Ethics", "Pedagogy"]
excerpt: "How communication faculties can integrate transparent AI literacy into research seminars."
featured_image: "/assets/images/featured-image/ai-seminar.jpg"
---

Write your essay here using `## Section Headings`, **bold text**, *italics*, and standard `[links](https://...)`.
```

---

## 10. Step 9: Site Settings, Colors, Languages & Troubleshooting FAQ

### 9.1 Customizing Address, Default Language & Your 4-Color Palette (`_config.yml`)
Open **`_config.yml`** at the root of your repository and click the **Pencil icon (✏️)**:

```yaml
url: "https://ayseyilmaz.github.io"
baseurl: ""
theme: academy-theme

default_lang: "tr"
languages: ["tr", "en"]

# Optional Theme Color Palette (Delete or leave blank to use built-in defaults)
colors:
  primary: "#03cc85"
  secondary: "#03bb7a"
  tertiary: "#2b2b36"
  quaternary: "#3182ce"
```

- **`url` & `baseurl`:**
  - If your repository is named **`ayseyilmaz.github.io`**, set `url: "https://ayseyilmaz.github.io"` and `baseurl: ""` (empty quotes!).
  - If your repository is named **`Academy`**, set `url: "https://ayseyilmaz.github.io"` and `baseurl: "/Academy"`.
- **`default_lang` & `languages`:**
  - Want English to open at your main homepage (`/`) and Turkish at `/tr/`? Change `default_lang: "en"` and `languages: ["en", "tr"]` (and make sure `pages/en/index.md` has `permalink: /` while `pages/tr/index.md` has `permalink: /tr/`).
  - Want a monolingual English-only site? Set `default_lang: "en"` and `languages: ["en"]`—the flag switcher automatically hides when only one language is listed.
- **`colors` (4-Color Institucional Palette):**
  - `primary`: Main accent color (buttons, date badges, active highlights—default emerald `#03cc85`).
  - `secondary`: Secondary badge/gradient accent (default `#03bb7a`).
  - `tertiary`: Dark sidebar, hero surfaces, and primary heading ink (default `#2b2b36`).
  - `quaternary`: Informational links, tags, and secondary highlights (default `#3182ce`).
  - You can paste your university's official hex colors (e.g., `"#8c1515"` for Stanford cardinal or `"#002147"` for Oxford blue), or omit `colors:` completely to use the default palette.

---

### 9.2 Troubleshooting & Frequently Asked Questions (6 Common Issues Solved)

#### 1. "I saved my ORCID iD, why haven't my ORCID publications appeared in `_publications/`?"
Check these three items in order:
1. **Workflow Write Permissions (Most Common):** Open **Settings → Actions → General → Workflow permissions**, confirm **Read and write permissions** is selected, and click **Save**. Without write permission, GitHub blocks the importer from saving new `.md` files into `_publications/`.
2. **Enable & Run the Workflow:** Open the **Actions** tab, click **Enable workflows** if prompted, select **Sync ORCID Publications** on the left, and click **Run workflow → Run workflow**.
3. **ORCID Visibility:** Log in to [orcid.org](https://orcid.org) and verify your works are marked **Everyone** (public icon), not *Trusted parties* or *Only me*.

#### 2. "A red `✕` appeared in the `Actions` tab after I edited a file! What went wrong?"
A red `✕` simply means there is a small punctuation or spacing typo inside a YAML index card (`--- ... ---`), so your previous working site remains safely online until you fix the typo.
- **How to find the exact line:** Click **Actions** → click the failed run with the red `✕` → click **Build Jekyll 4 Site** → read the error line near the bottom (for example: `Error: YAML Exception reading /github/workspace/_data/person.yml: (<unknown>): did not find expected key while parsing a block mapping at line 28`).
- **99% of YAML typos are one of two things:**
  1. An unclosed double quotation mark `"` on that line (or an extra `"` pasted in the middle of a sentence).
  2. Misaligned leading spaces (e.g., 3 spaces instead of 2 or 4 spaces, or a `Tab` character).

#### 3. "My profile photo, publication cover image, or CV PDF shows a broken icon / 404!"
- Check **exact file path and uppercase/lowercase letters**:
  - If you uploaded `Ayse-Yilmaz.JPG` into `assets/images/`, writing `avatar: "/assets/images/ayse-yilmaz.jpg"` will fail on GitHub Pages because `.JPG` and `.jpg` (and `A` vs `a`) do not match!
  - Always start asset paths with a leading slash: `"/assets/images/..."` (never `"assets/images/..."` without the leading `/`).

#### 4. "My newly created page or course does not show up in the menu or language switcher!"
- **Missing from the Sidebar Menu:**
  - Make sure custom pages are created inside **`pages/tr/`** or **`pages/en/`** (not at the repository root), that `nav_exclude: true` is **not** set on top-level menu pages, and that `lang` matches the folder (`lang: "tr"` inside `pages/tr/`, `lang: "en"` inside `pages/en/`).
- **Missing from the Courses List or Language Switcher:**
  - On a main course file, ensure `layout: "lesson/single"` is set.
  - Ensure both the Turkish and English files share the **exact same `ref`** string (e.g., `ref: "data-journalism"` in both files) and distinct `lang` values (`"tr"` vs `"en"`).

#### 5. "How often do automatic ORCID updates run, and how do I trigger an immediate update?"
- **Automatic Schedule & Change Detection:** By default, `.github/workflows/sync-orcid.yml` runs automatically (a) whenever you edit and save `_data/person.yml` or `_config.yml`, and (b) automatically on the **1st of every month at 03:00 UTC** (`cron: "0 3 1 * *"`). *(Tip: If you prefer **weekly** automatic checks every Monday at 03:00 UTC, open `.github/workflows/sync-orcid.yml` and change `"0 3 1 * *"` to `"0 3 * * 1"`.)*
- **Immediate On-Demand Sync (Anytime in 10 Seconds):** Just published a new paper on ORCID today? Open your repository's **Actions** tab → click **Sync ORCID Publications** → click **Run workflow → Run workflow**. Within one minute, your new publication appears in `_publications/`.

#### 6. "How do I turn off ORCID sync completely (or remove automatically imported ORCID files)?"
1. Open **`_data/person.yml`** and set `orcid` to empty double quotes:
   ```yaml
   socials:
     orcid: ""
   ```
2. Click **Commit changes**.
3. `Sync ORCID Publications` runs automatically, removes **only** the files tagged `scraped_by: "orcid"`, and leaves all of your manually created publications 100% untouched!

---

## Optional Appendix: Previewing on Your Own Computer (Advanced / Optional)

> *You never need this section to build, edit, or publish your website on GitHub. This appendix is included solely for technical users who already have Ruby (`>= 3.1`), Bundler, Python 3, and Git installed and wish to preview edits offline before pushing.*

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
bundle install
./serve.sh          # Live local preview at http://localhost:4000
./serve.sh --build  # Build static files into ./_site
```

- `bundle exec academy-sync` — Run ORCID publication synchronization locally.
- `bundle exec academy-verify --skip-network` — Validate all Markdown front-matter cards locally.
