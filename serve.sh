#!/usr/bin/env bash
# ==============================================================================
# Academy Theme - Local Development Helper
# Usage:
#   ./serve.sh           -> Rebuild JS bundle & serve ../academy-starter at http://localhost:4000
#   ./serve.sh --build   -> Rebuild JS bundle & build ../academy-starter (or theme) locally
# ==============================================================================
set -e

if [ -d "$HOME/.rbenv/shims" ]; then
  export PATH="$HOME/.rbenv/shims:$PATH"
fi

THEME_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STARTER_DIR="$(cd "$THEME_DIR/.." && pwd)/academy-starter"

if [ -d "$STARTER_DIR" ] && [ -f "$STARTER_DIR/serve.sh" ]; then
  echo "[INFO] Delegating local preview/build to sibling starter site: $STARTER_DIR"
  ACADEMY_THEME_PATH="$THEME_DIR" exec "$STARTER_DIR/serve.sh" "$@"
fi

echo "[INFO] Bundling theme JavaScript modules..."
python3 "$THEME_DIR/scripts/bundle_js.py" --root "$THEME_DIR"

cd "$THEME_DIR"
CONFIGS="_config.yml"
if [ -f "_config-local.yml" ]; then
  CONFIGS="${CONFIGS},_config-local.yml"
fi

if [ "${1:-}" = "--build" ]; then
  shift
  bundle exec jekyll build --config "${CONFIGS}" "$@"
else
  bundle exec jekyll serve --config "${CONFIGS}" --livereload "$@"
fi
