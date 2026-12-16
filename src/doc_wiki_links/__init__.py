"""Wikilink vault analysis."""

from .core import extract_links, scan_vault, slugify_heading

__version__ = "0.1.0"
__all__ = ["extract_links", "scan_vault", "slugify_heading"]
