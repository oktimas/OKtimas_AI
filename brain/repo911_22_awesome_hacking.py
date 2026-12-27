"""repo911 #22 — Awesome-Hacking.

Upstream : https://github.com/Hack-with-Github/Awesome-Hacking
Category : security
Tier     : declaration only — all behaviour lives in brain/repo911_core.py
Gate     : every upstream read needs approved=True; no LLM call, no network

Migrated from the 2026-12-07 legacy card by scripts/repo911_migrate_legacy.py
(licence evidence preserved verbatim from that card).
"""

from brain.repo911_core import adapter as _adapter

NUMBER = 22
LABEL = 'Awesome-Hacking'
SLUG = 'hack-with-github__awesome-hacking'
REPO = 'https://github.com/Hack-with-Github/Awesome-Hacking'
CATEGORY = 'security'

_A = _adapter(
    NUMBER,
    license='CC0-1.0',
    license_note='CC0 public domain; data-index adapter (defensive security reference)',
    style='index',
)

info = _A.info
tool_info = _A.tool_info
catalog_approved = _A.catalog_approved
tool_catalog = _A.tool_catalog
readme_approved = _A.readme_approved
tool_readme = _A.tool_readme
search_approved = _A.search_approved
tool_search = _A.tool_search
probe_approved = _A.probe_approved
tool_probe = _A.tool_probe
