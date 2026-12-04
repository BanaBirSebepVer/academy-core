"""
Pluggable Scraper Registry for Academy Engine
-----------------------------------------------------------------------------
Register additional scraper modules (e.g., CourseListScraper, ScholarScraper)
in `REGISTERED_SCRAPERS` below. Every module inherits from `BaseScraper` and
automatically supports all languages configured in `_config.yml` as well as
automatic cleanup when its source key in `_data/person.yml` is cleared.
"""

from .base import BaseScraper, ScraperContext
from .orcid import OrcidScraper

REGISTERED_SCRAPERS: list[BaseScraper] = [
    OrcidScraper(),
]

__all__ = ["BaseScraper", "ScraperContext", "OrcidScraper", "REGISTERED_SCRAPERS"]
