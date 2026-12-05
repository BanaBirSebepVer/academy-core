#!/usr/bin/env python3
"""
Academy Theme - Unified Modular Scraper Runner
Location: scripts/sync_data.py (exposed as `bundle exec academy-sync`)
-----------------------------------------------------------------------------
Executes all registered data scraper modules (or a specific `--module`) against
the current downstream repository (`--root` or current working directory).
"""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrapers import REGISTERED_SCRAPERS, ScraperContext


def main(argv=None) -> int:
    default_root = os.environ.get("ACADEMY_SITE_ROOT") or str(Path.cwd())
    parser = argparse.ArgumentParser(description="Run Academy modular data scrapers.")
    parser.add_argument("--root", default=default_root, help="Target Jekyll site root directory.")
    parser.add_argument("--module", "-m", help="Run only a specific scraper module (e.g., 'orcid').")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying files.")
    args = parser.parse_args(argv)

    ctx = ScraperContext(repo_root=Path(args.root).resolve())
    print("=" * 70)
    print(f"Academy Modular Data Sync | Site: {ctx.repo_root} | Languages: {', '.join(ctx.languages)}")
    if args.dry_run:
        print("Mode: DRY-RUN (no files will be written or deleted)")
    print("=" * 70)

    selected = [
        s for s in REGISTERED_SCRAPERS
        if not args.module or s.name == args.module.strip().lower()
    ]
    if not selected:
        available = ", ".join(s.name for s in REGISTERED_SCRAPERS)
        print(f"[ERROR] Unknown scraper module '{args.module}'. Available: {available}", file=sys.stderr)
        return 1

    for scraper in selected:
        scraper.run(ctx, dry_run=args.dry_run)

    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
