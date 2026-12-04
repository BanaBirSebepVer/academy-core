#!/usr/bin/env python3
"""
Backward-compatible CLI entrypoint for ORCID synchronization.
Delegates to the modular scraper runner (`scripts/sync_data.py --module orcid`).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync_data import main


if __name__ == "__main__":
    extra_args = [a for a in sys.argv[1:] if a != "--module"]
    sys.exit(main(["--module", "orcid", *extra_args]))
