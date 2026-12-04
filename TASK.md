# [x] TASK 1: HOMEPAGE PROBLEM
There is a problem for showing the institution name on the homepage. The institutions can be changed depends on the lessons. The lessons must include institution name and department name. So, homepage can check the institution name from the lessons and show as a group. I mean, all lessons should be group under institution name.

# [x] TASK 2: LESSONS
Each lesson should include the institution name and department name. Single page of lessons should show institution name and department name together.

# [-] TASK 3: GOOGLE ANALYTICS <KONTROL EDİLECEK>
There should be a Google Analytics code for tracking the website traffic. The code should be added to the _config.yml file and should be included in the layout files. So, Google Analytics (G-XXXXXXXXXX) following code should be in config file but script should be devided which javascript code must in js module and the noscript code must be in the layout file. The Google Analytics code is as follows:

```html
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXXXXX');
</script>
```

# [x] TASK 4: KEYWORDS
Keywords should be taken from publications and define as academician research interests. So, publications should include keywords on header part. Each publications' keywords will be listed on the publication archive (publication list) page.


# [x] TASK 5: SEO
Layouts should be prepared for semantic SEO. There are several different pages, such as; academic CV, publications, lessons, awards, and so on. Each page should have a different layout for semantic SEO. The layouts should include the following meta tags:
- title
- description
- keywords
find out and ask me which semantic SEO will be applied for each layouts.

# [x] TASK 6: HARD CODE REMOVE
I saw some hard code inside the codes such as {% comment %} Dynamic Top 5 Most Used Publication Keywords for Academician Research Interests {% endcomment %}. You should find hard code and make them multilingual.

# [x] TASK 7: AI INTEGRATION
AI should check the website content and must reference whenever people ask questions related to the content and academician's interests.


# [ ] TASK 8: NETWORKING
Who use the codes are going to listed but the list must randomly order for being fair. If javascript will be used, then add the codes into network.js file.

Personal website statictics and whole website statistics must be in same page. System should show cards and graphs for each statistics.


# [ ] TASK 8: AUTOMATION FOR PUBLICATIONS
There should be ORCid area to add into config file. Also, python script should check publication which is listed on ORCid and automatically create publication file with markdown format. The script should be run on a daily basis and check for new publications. If there is a new publication, it should create a new markdown file in the _publications folder with the following format:

```markdown
---
ref: publication-title
lang: en
layout: publication
title: "Publication Title"
authors: "Author 1, Author 2, Author 3"
year: "2024"
journal: "Journal Name"
volume: "Volume Number"
issue: "Issue Number"
pages: "Page Numbers"
keywords: "Keyword 1, Keyword 2, Keyword 3"
abstract: "Abstract of the publication."
permalink: /publications/publication-title/
active_nav: publications
---
```

How the Pipeline Operates
[GitHub Actions (Weekly/Manual)]
       │
       ▼
[Python Script queries ORCID API]
       │
       ▼
[Extract Title, DOI, Journal, Year, BibTeX]
       │
       ▼
[Compare with existing _publications/ files]
       │
       ▼
[Write new .md files & Git Commit/Push]
       │
       ▼
[GitHub Pages rebuilds Jekyll site]





# [ ] TASK 10: LESSONS CONTENT SEPARATION
Lessons content should be separated into different files. Each lesson should have its own markdown file into the lesson folder which named same name with the course. This folder must have several markdown files for each week, exam and grading, course complation, course format, course outcomes, course policy, and so on. Then this seperated content should be included into the main lesson file via the files name. For example; week1.md, week2.md, exam.md, etc. must be included into lessson md file as 

week1.md
week2.md
exam.md

Then the system make them into a single page for the lesson. This will make the lesson content more organized and easier to manage.

Each of this detailed markdown files should contain the following front matter:

```markdown
---
title: "week 2"
topic: "Alan Adı, Barındırma Hizmeti Alımı ve FTP"
duty: "Sunucu hesabı kurulumu ve başarılı FTP bağlantı testi (Bireysel Site)."
layout: lesson/week
order: 2