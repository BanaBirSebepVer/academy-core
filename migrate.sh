#!/usr/bin/env bash
# ==============================================================================
# migrate.sh - macOS POSIX-Compliant Idempotent Jekyll Multilingual Migration
# ==============================================================================
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$BASE_DIR"

echo "==> [1/6] Ensuring multilingual directory skeleton exists..."
mkdir -p _lessons/tr _lessons/en
mkdir -p _posts/tr _posts/en
mkdir -p _publications/tr _publications/en
mkdir -p pages/tr pages/en
mkdir -p _data/locales

# Helper: Safely insert front matter keys using macOS BSD sed
inject_front_matter() {
  local file="$1"
  local lang="$2"
  local ref="$3"

  # Only process files that have standard front matter starting with '---'
  if [ -f "$file" ] && head -n 1 "$file" | grep -q "^---"; then
    if ! grep -q "^lang:" "$file"; then
      sed -i '' "1a\\
lang: $lang
" "$file"
    fi
    if ! grep -q "^ref:" "$file"; then
      sed -i '' "1a\\
ref: $ref
" "$file"
    fi
  fi
}

echo "==> [2/6] Migrating _lessons (preserving nested syllabus structures)..."
for item in _lessons/*; do
  [ -e "$item" ] || continue
  name="$(basename "$item")"
  
  # Skip already migrated language subdirectories
  if [ "$name" = "tr" ] || [ "$name" = "en" ]; then
    continue
  fi

  if [[ "$name" =~ "social-media" ]] || [[ "$name" =~ "english" ]]; then
    target_lang="en"
  else
    target_lang="tr"
  fi

  echo "    Moving lesson: $name -> _lessons/$target_lang/$name"
  mv "$item" "_lessons/$target_lang/$name"
done

# Localize permalinks and inject lang/ref in _lessons
find _lessons/tr -name "*.md" -type f | while read -r md_file; do
  slug="$(basename "$(dirname "$md_file")")"
  inject_front_matter "$md_file" "tr" "$slug"
  # Standardize Turkish lesson permalinks from /lessons/ to /dersler/
  if grep -q "^permalink: /lessons/" "$md_file"; then
    sed -i '' 's|^permalink: /lessons/|permalink: /dersler/|' "$md_file"
  fi
done

find _lessons/en -name "*.md" -type f | while read -r md_file; do
  slug="$(basename "$(dirname "$md_file")")"
  inject_front_matter "$md_file" "en" "$slug"
done

echo "==> [3/6] Migrating _publications..."
for item in _publications/*; do
  [ -e "$item" ] || continue
  name="$(basename "$item")"
  [ "$name" = "tr" ] || [ "$name" = "en" ] && continue

  target_lang="en"
  echo "    Moving publication: $name -> _publications/$target_lang/$name"
  mv "$item" "_publications/$target_lang/$name"
done

find _publications/en -name "*.md" -type f | while read -r md_file; do
  name="$(basename "$md_file")"
  slug="${name%.md}"
  inject_front_matter "$md_file" "en" "$slug"
done

find _publications/tr -name "*.md" -type f | while read -r md_file; do
  name="$(basename "$md_file")"
  slug="${name%.md}"
  inject_front_matter "$md_file" "tr" "$slug"
done

echo "==> [4/6] Migrating _posts..."
for item in _posts/*; do
  [ -e "$item" ] || continue
  name="$(basename "$item")"
  [ "$name" = "tr" ] || [ "$name" = "en" ] && continue

  target_lang="tr"
  echo "    Moving post: $name -> _posts/$target_lang/$name"
  mv "$item" "_posts/$target_lang/$name"
done

find _posts/tr -name "*.md" -type f | while read -r md_file; do
  name="$(basename "$md_file")"
  # Strip YYYY-MM-DD- date prefix for clean ref slug
  slug="$(echo "${name%.md}" | sed -E 's/^[0-9]{4}-[0-9]{2}-[0-9]{2}-//')"
  inject_front_matter "$md_file" "tr" "$slug"
done

find _posts/en -name "*.md" -type f | while read -r md_file; do
  name="$(basename "$md_file")"
  slug="$(echo "${name%.md}" | sed -E 's/^[0-9]{4}-[0-9]{2}-[0-9]{2}-//')"
  inject_front_matter "$md_file" "en" "$slug"
done

echo "==> [5/6] Migrating static pages (including carmen.md and diving.md)..."
if [ -f "pages/en.md" ]; then
  echo "    Moving pages/en.md -> pages/en/index.md"
  mv "pages/en.md" "pages/en/index.md"
fi

for item in pages/*.md; do
  [ -e "$item" ] || continue
  name="$(basename "$item")"
  echo "    Moving page: $name -> pages/tr/$name"
  mv "$item" "pages/tr/$name"
done

# Localize pages/tr slugs and front matter
if [ -f "pages/tr/academic.md" ]; then
  inject_front_matter "pages/tr/academic.md" "tr" "academic"
  sed -i '' 's|^permalink: /academic/|permalink: /akademik/|' "pages/tr/academic.md"
fi
if [ -f "pages/tr/lessons.md" ]; then
  inject_front_matter "pages/tr/lessons.md" "tr" "lessons"
  sed -i '' 's|^permalink: /lessons/|permalink: /dersler/|' "pages/tr/lessons.md"
fi
if [ -f "pages/tr/publications.md" ]; then
  inject_front_matter "pages/tr/publications.md" "tr" "publications"
  sed -i '' 's|^permalink: /publications/|permalink: /yayinlar/|' "pages/tr/publications.md"
fi
if [ -f "pages/tr/projects.md" ]; then
  inject_front_matter "pages/tr/projects.md" "tr" "projects"
  sed -i '' 's|^permalink: /projects/|permalink: /projeler/|' "pages/tr/projects.md"
fi
if [ -f "pages/tr/post.md" ]; then
  inject_front_matter "pages/tr/post.md" "tr" "post"
  sed -i '' 's|^permalink: /post/|permalink: /yazilar/|' "pages/tr/post.md"
fi
if [ -f "pages/tr/contact.md" ]; then
  inject_front_matter "pages/tr/contact.md" "tr" "contact"
  sed -i '' 's|^permalink: /contact/|permalink: /iletisim/|' "pages/tr/contact.md"
fi
if [ -f "pages/tr/diving.md" ]; then
  inject_front_matter "pages/tr/diving.md" "tr" "diving"
  sed -i '' 's|^permalink: /diving/|permalink: /dalis/|' "pages/tr/diving.md"
fi
if [ -f "pages/tr/carmen.md" ]; then
  inject_front_matter "pages/tr/carmen.md" "tr" "carmen"
fi

# Ensure root index.md and pages/en/index.md have matching ref
if [ -f "index.md" ]; then
  inject_front_matter "index.md" "tr" "home"
fi
if [ -f "pages/en/index.md" ]; then
  inject_front_matter "pages/en/index.md" "en" "home"
fi

# Generate corresponding English pages in pages/en if missing
echo "==> [6/6] Ensuring English companion pages exist in pages/en/..."
EN_PAGES=(
  "academic.md|Academic Curriculum Vitae|page|/en/academic/|academic"
  "lessons.md|Taught Courses|lesson/archive|/en/lessons/|lessons"
  "publications.md|Publications|publication/archive|/en/publications/|publications"
  "projects.md|Projects & Research|project/archive|/en/projects/|projects"
  "post.md|Posts & Articles|post/archive|/en/posts/|post"
  "contact.md|Contact|page|/en/contact/|contact"
  "diving.md|Diving|page|/en/diving/|diving"
  "carmen.md|Carmen|page|/en/carmen/|carmen"
)

for entry in "${EN_PAGES[@]}"; do
  IFS='|' read -r page_file title layout permalink ref <<< "$entry"
  target_file="pages/en/$page_file"
  if [ ! -f "$target_file" ]; then
    echo "    Creating English page: $target_file ($title)"
    cat <<EOF > "$target_file"
---
layout: $layout
title: "$title"
permalink: $permalink
lang: en
ref: $ref
---
EOF
  fi
done

echo "==> Multilingual structure migration completed successfully!"
